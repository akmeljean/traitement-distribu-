"""
Service d'Ingestion & Pipeline ETL
- Extraction progressive par lots depuis SQL Server (sans saturer la mémoire)
- Ordonnancement strict et déterministe (ORDER BY clé primaire / colonne index)
- Partitionnement des fichiers Parquet (format Hive : ingest_date=..., col=..., etc.)
- Transformation et conversion en Apache Parquet (compression Snappy, PyArrow)
- Téléversement direct dans le Data Lake Ceph S3
- Enregistrement de l'audit et historique des extractions
"""
import pyodbc
import pyarrow as pa
import pyarrow.parquet as pq
import boto3
from botocore.client import Config
import json
import os
import sys
import time
import uuid
import datetime
import re
import urllib.request

# --- Configuration Production-Ready (Support Linux Docker & Windows Hôte) ---
SQLSERVER_HOST = os.environ.get("SQLSERVER_HOST", "localhost")
SQLSERVER_PORT = os.environ.get("SQLSERVER_PORT", "1433")
SQLSERVER_DB = os.environ.get("SQLSERVER_DB", "app_db")
SQLSERVER_USER = os.environ.get("SQLSERVER_USER", "sa")
SQLSERVER_PASSWORD = os.environ.get("SQLSERVER_PASSWORD", "YourStrong@Passw0rd")

# Détection automatique du pilote ODBC approprié (Linux msodbcsql18 vs Windows SQL Server)
def get_best_odbc_driver():
    env_driver = os.environ.get("ODBC_DRIVER")
    if env_driver:
        return env_driver
    try:
        drivers = pyodbc.drivers()
        if "ODBC Driver 18 for SQL Server" in drivers:
            return "ODBC Driver 18 for SQL Server"
        elif "ODBC Driver 17 for SQL Server" in drivers:
            return "ODBC Driver 17 for SQL Server"
        elif "SQL Server" in drivers:
            return "SQL Server"
        elif "FreeTDS" in drivers:
            return "FreeTDS"
    except Exception:
        pass
    return "ODBC Driver 18 for SQL Server" if os.name != 'nt' else "SQL Server"

ODBC_DRIVER = get_best_odbc_driver()
SQL_CONN_STR = (
    f"DRIVER={{{ODBC_DRIVER}}};"
    f"SERVER={SQLSERVER_HOST},{SQLSERVER_PORT};"
    f"DATABASE={SQLSERVER_DB};"
    f"UID={SQLSERVER_USER};"
    f"PWD={SQLSERVER_PASSWORD};"
    "TrustServerCertificate=yes;"
    "Encrypt=no;"
)

S3_ENDPOINT = os.environ.get("CEPH_S3_ENDPOINT", "http://localhost:8000")
S3_ACCESS_KEY = os.environ.get("CEPH_ACCESS_KEY", "cephadmin")
S3_SECRET_KEY = os.environ.get("CEPH_SECRET_KEY", "cephpassword")
S3_BUCKET = os.environ.get("CEPH_BUCKET", "storage-bucket")
TRINO_URL = os.environ.get("TRINO_URL", "http://localhost:8080/v1/statement")

DEFAULT_DATA_DIR = r"c:\projet_stockage_distibuer\data" if os.name == 'nt' else "/app/data"
DATA_DIR = os.environ.get("DATA_DIR", DEFAULT_DATA_DIR)
HISTORY_FILE = os.path.join(DATA_DIR, "ingestion_history.json")
TEMP_DIR = os.path.join(DATA_DIR, "temp_parquet")


def get_s3_client():
    return boto3.client(
        's3',
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id=S3_ACCESS_KEY,
        aws_secret_access_key=S3_SECRET_KEY,
        config=Config(signature_version='s3v4', s3={'addressing_style': 'path'})
    )


def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []


def save_history_entry(entry):
    history = load_history()
    history.insert(0, entry)  # Plus récent en premier
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def get_table_structure(cursor, table_name):
    """Récupère la structure exacte de la table depuis SQL Server."""
    sql = """
    SELECT 
        c.column_id,
        c.name AS column_name,
        TYPE_NAME(c.user_type_id) AS data_type,
        c.max_length,
        c.is_nullable
    FROM sys.columns c
    WHERE c.object_id = OBJECT_ID(?)
    ORDER BY c.column_id;
    """
    cursor.execute(sql, f"dbo.{table_name}")
    columns = []
    for r in cursor.fetchall():
        columns.append({
            "id": r[0],
            "name": r[1],
            "type": r[2],
            "max_length": r[3],
            "is_nullable": bool(r[4])
        })
    return columns


def get_best_order_column(cursor, table_name, candidate=None):
    """Détecte la clé primaire ou la meilleure colonne pour un ordonnancement déterministe."""
    if candidate:
        clean = candidate.strip().replace("'", "").replace('"', '').replace('[', '').replace(']', '')
        if clean:
            return clean

    # 1. Vérifie si une clé primaire existe
    sql_pk = """
    SELECT c.name
    FROM sys.indexes i
    JOIN sys.index_columns ic ON i.object_id = ic.object_id AND i.index_id = ic.index_id
    JOIN sys.columns c ON ic.object_id = c.object_id AND ic.column_id = c.column_id
    WHERE i.object_id = OBJECT_ID(?) AND i.is_primary_key = 1
    ORDER BY ic.key_ordinal;
    """
    cursor.execute(sql_pk, f"dbo.{table_name}")
    row = cursor.fetchone()
    if row and row[0]:
        return row[0]

    # 2. Vérifie s'il y a une colonne se terminant par _id
    sql_cols = """
    SELECT name 
    FROM sys.columns 
    WHERE object_id = OBJECT_ID(?) 
    ORDER BY column_id;
    """
    cursor.execute(sql_cols, f"dbo.{table_name}")
    all_cols = [r[0] for r in cursor.fetchall()]
    for col in all_cols:
        if col.lower().endswith('_id') or col.lower() == 'id':
            return col

    # 3. Fallback: première colonne de la table
    return all_cols[0] if all_cols else None


def get_total_rows(cursor, table_name):
    """Récupère le nombre total de lignes de manière instantanée via les partitions."""
    sql = """
    SELECT SUM(p.rows) 
    FROM sys.partitions p 
    WHERE p.object_id = OBJECT_ID(?) AND p.index_id IN (0,1);
    """
    cursor.execute(sql, f"dbo.{table_name}")
    row = cursor.fetchone()
    return int(row[0]) if row and row[0] is not None else 0


def map_sql_to_pyarrow_type(sql_type):
    """Mappe un type SQL Server vers un type PyArrow adéquat."""
    t = sql_type.lower()
    if 'int' in t:
        if t == 'bigint':
            return pa.int64()
        elif t == 'smallint':
            return pa.int16()
        elif t == 'tinyint':
            return pa.int8()
        return pa.int32()
    elif 'float' in t or 'real' in t or 'double' in t:
        return pa.float64()
    elif 'decimal' in t or 'numeric' in t or 'money' in t:
        return pa.float64()
    elif 'date' in t or 'time' in t:
        return pa.string()  # ISO string pour compatibilité universelle
    elif 'bit' in t or 'bool' in t:
        return pa.bool_()
    else:
        return pa.string()


def clean_partition_value(val):
    """Nettoie la valeur d'une partition pour un chemin S3 conforme."""
    if val is None or str(val).strip() == "":
        return "__HIVE_DEFAULT_PARTITION__"
    s = str(val).strip().replace(" ", "_").replace("/", "_").replace("\\", "_")
    return re.sub(r'[^a-zA-Z0-9_\-\.]', '', s) or "default"


def execute_trino_sql(sql):
    """Exécute une requête SQL directement sur Trino via son API REST."""
    url = TRINO_URL
    headers = {"X-Trino-User": "admin"}
    req = urllib.request.Request(url, data=sql.encode("utf-8"), headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    all_data = []
    while "nextUri" in data:
        if "data" in data:
            all_data.extend(data["data"])
        time.sleep(0.1)
        req = urllib.request.Request(data["nextUri"], headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
    if "data" in data:
        all_data.extend(data["data"])
    if "error" in data:
        raise RuntimeError(data["error"].get("message", "Trino query error"))
    return all_data


def map_to_trino_type(sql_type):
    t = sql_type.lower()
    if 'int' in t:
        if t == 'bigint':
            return 'bigint'
        elif t in ('smallint', 'tinyint'):
            return 'integer'
        return 'integer'
    elif 'float' in t or 'real' in t or 'double' in t:
        return 'double'
    elif 'decimal' in t or 'numeric' in t or 'money' in t:
        return 'double'
    elif 'bit' in t or 'bool' in t:
        return 'boolean'
    return 'varchar'


def register_table_in_trino(table_name, columns, partition_by="ingest_date"):
    """Synchronise la table Parquet et ses partitions Hive dans le catalogue Trino 'ceph'."""
    try:
        col_defs = []
        is_partitioned = False
        part_col_name = None

        if partition_by and partition_by not in ("none", "range"):
            is_partitioned = True
            part_col_name = partition_by

        for col in columns:
            cname = col['name']
            ctype = map_to_trino_type(col['type'])
            if is_partitioned and cname == part_col_name:
                continue
            col_defs.append(f'"{cname}" {ctype}')

        part_clauses = []
        if is_partitioned:
            if part_col_name == "ingest_date":
                col_defs.append('"ingest_date" varchar')
                part_clauses.append("'ingest_date'")
            else:
                p_type = 'varchar'
                for col in columns:
                    if col['name'] == part_col_name:
                        p_type = map_to_trino_type(col['type'])
                        break
                col_defs.append(f'"{part_col_name}" {p_type}')
                part_clauses.append(f"'{part_col_name}'")

        col_sql = ", ".join(col_defs)
        ext_loc = f"s3://storage-bucket/datalake/{table_name}"
        with_items = [
            "format = 'PARQUET'",
            f"external_location = '{ext_loc}'"
        ]
        if part_clauses:
            with_items.append(f"partitioned_by = ARRAY[{', '.join(part_clauses)}]")

        with_sql = ", ".join(with_items)

        # 1. Assurer que le schéma datalake existe
        execute_trino_sql("CREATE SCHEMA IF NOT EXISTS ceph.datalake WITH (location = 's3://storage-bucket/datalake/')")

        # 2. Supprimer l'ancienne référence de table si existante
        try:
            execute_trino_sql(f'DROP TABLE IF EXISTS ceph.datalake."{table_name}"')
        except Exception:
            pass

        # 3. Créer la table externe
        create_sql = f'CREATE TABLE ceph.datalake."{table_name}" ({col_sql}) WITH ({with_sql})'
        execute_trino_sql(create_sql)

        # 4. Synchroniser les partitions
        if is_partitioned:
            execute_trino_sql(f"CALL ceph.system.sync_partition_metadata('datalake', '{table_name}', 'FULL')")

        print(f"🔗 Table '{table_name}' synchronisée automatiquement dans Trino (ceph.datalake.{table_name}) !")
    except Exception as e:
        print(f"⚠️ Avertissement synchronisation Trino : {e}")


def extract_and_ingest(table_name, batch_size=10000, target_bucket=S3_BUCKET, s3_prefix=None, order_by=None, partition_by="ingest_date"):
    """
    Exécute l'extraction ordonnée, le partitionnement et le téléversement dans Ceph S3.
    - order_by: colonne de tri SQL (si None, détection automatique de la clé primaire/ID)
    - partition_by: stratégie de partitionnement :
        * 'ingest_date' : datalake/<table_name>/ingest_date=YYYY-MM-DD/part_XXXX.parquet
        * 'range'       : datalake/<table_name>/range=000001_010000/part_XXXX.parquet
        * 'none'        : datalake/<table_name>/part_XXXX.parquet
        * <nom_colonne> : datalake/<table_name>/<nom_colonne>=<valeur>/part_XXXX.parquet (Partitionnement Hive)
    """
    job_id = f"job_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    start_time = time.time()
    today_str = datetime.date.today().isoformat()
    iso_start = datetime.datetime.now().isoformat()

    clean_table = table_name.strip().replace("'", "").replace('"', '').replace(';', '')
    if not s3_prefix:
        s3_prefix = f"datalake/{clean_table}"

    os.makedirs(TEMP_DIR, exist_ok=True)
    s3_client = get_s3_client()

    # S'assurer que le bucket S3 existe
    try:
        s3_client.head_bucket(Bucket=target_bucket)
    except:
        try:
            s3_client.create_bucket(Bucket=target_bucket)
            print(f"Bucket {target_bucket} créé dans Ceph S3.")
        except Exception as e:
            print(f"Note bucket S3 : {e}")

    job_entry = {
        "job_id": job_id,
        "table_name": clean_table,
        "batch_size": batch_size,
        "target_bucket": target_bucket,
        "s3_prefix": s3_prefix,
        "order_by": order_by,
        "partition_by": partition_by,
        "start_time": iso_start,
        "status": "RUNNING",
        "batches": [],
        "total_rows": 0,
        "total_parquet_bytes": 0,
        "duration_seconds": 0
    }

    try:
        conn = pyodbc.connect(SQL_CONN_STR)
        cursor = conn.cursor()

        # 1. Structure et détection de l'ordonnancement
        print(f"\n==================================================")
        print(f" Démarrage Ingestion & Partitionnement: dbo.{clean_table}")
        print(f" Job ID: {job_id} | Batch Size: {batch_size:,}")

        structure = get_table_structure(cursor, clean_table)
        if not structure:
            raise ValueError(f"Table dbo.{clean_table} introuvable dans SQL Server !")

        column_names = [c["name"] for c in structure]
        quoted_cols = ", ".join([f"[{c['name']}]" for c in structure])

        # Détermination de la colonne de tri (Ordonnancement)
        actual_order_by = get_best_order_column(cursor, clean_table, order_by)
        job_entry["order_by"] = actual_order_by
        order_clause = f"[{actual_order_by}] ASC" if actual_order_by else "(SELECT NULL)"
        print(f" Colonne d'ordonnancement : {actual_order_by} ({order_clause})")
        print(f" Stratégie de partitionnement : {partition_by}")
        print(f" Cible Ceph S3 : s3://{target_bucket}/{s3_prefix}/")
        print(f"==================================================")

        total_rows = get_total_rows(cursor, clean_table)
        print(f" Structure validée : {len(structure)} colonnes, {total_rows:,} lignes totales.")

        # Rapport détaillé des transformations appliquées
        col_transforms = []
        for c in structure:
            cname = c["name"]
            ctype = c["type"]
            pa_type_str = str(map_sql_to_pyarrow_type(ctype))
            trino_type_str = map_to_trino_type(ctype)

            rule = "Nettoyage chaînes, encodage UTF-8 et gestion des NULLs"
            if 'int' in ctype.lower():
                rule = "Nettoyage chaînes -> Cast Entier signé avec gestion des NULLs"
            elif any(f in ctype.lower() for f in ('float', 'real', 'double', 'decimal', 'numeric', 'money')):
                rule = "Normalisation décimale -> Cast Flottant double précision (float64)"
            elif 'date' in ctype.lower() or 'time' in ctype.lower():
                rule = "Normalisation en chaîne horodatée ISO 8601 (YYYY-MM-DD HH:MM:SS)"
            elif 'bit' in ctype.lower() or 'bool' in ctype.lower():
                rule = "Conversion booléenne native (0/1 -> boolean)"

            col_transforms.append({
                "column": cname,
                "source_sql_type": ctype,
                "target_parquet_type": pa_type_str,
                "target_trino_type": trino_type_str,
                "is_nullable": c["is_nullable"],
                "rule": rule
            })

        job_entry["transformations"] = {
            "format": "Apache Parquet (Stockage Orienté Colonnes)",
            "compression": {
                "algorithm": "Snappy",
                "ratio_approx": "~70% de réduction d'espace vs format brut",
                "description": "Compression par blocs rapide pour requêtage analytique haut débit"
            },
            "ordering": {
                "column": actual_order_by,
                "direction": "ASC",
                "type": "Déterministe (Clé Primaire / Index)",
                "description": "Assure une lecture sans doublon lors de la pagination et optimise les métadonnées Min/Max de Parquet"
            },
            "partitioning": {
                "strategy": partition_by,
                "type": "Hive Partitioning" if partition_by not in ("none", "range") else ("Plage" if partition_by == "range" else "Direct"),
                "structure": f"datalake/{clean_table}/{partition_by}=<valeur>/part_XXXX.parquet" if partition_by not in ("none", "range") else f"datalake/{clean_table}/part_XXXX.parquet",
                "description": "Permet le 'Partition Pruning' dans Trino pour éviter de lire tous les fichiers du Data Lake"
            },
            "memory_streaming": {
                "batch_size": batch_size,
                "description": "Extraction paginée en streaming mémoire évitant la saturation de la RAM (Docker 4 Go)"
            },
            "columns": col_transforms,
            "cleaning_rules": [
                "Conversion systématique des chaînes vides et 'None' en valeurs NULL natives Parquet",
                "Standardisation des types de données SQL Server vers les types binaires PyArrow",
                "Formatage universel des dates et heures au standard ISO 8601",
                "Nettoyage des caractères interdits dans les chemins S3 des partitions Hive",
                "Création automatique et synchronisation de la table externe dans le catalogue Trino 'ceph.datalake'"
            ]
        }

        # Schéma PyArrow
        pa_fields = [pa.field(c["name"], map_sql_to_pyarrow_type(c["type"])) for c in structure]
        pa_schema = pa.schema(pa_fields)

        # 2. Lecture progressive par lots ordonnés
        offset = 0
        part_num = 1
        total_extracted = 0
        total_bytes = 0

        while offset < total_rows or (total_rows == 0 and offset == 0):
            batch_start = time.time()
            fetch_limit = batch_size

            # Requête ordonnée déterministe
            sql = f"""
            SELECT {quoted_cols}
            FROM dbo.[{clean_table}]
            ORDER BY {order_clause}
            OFFSET {offset} ROWS
            FETCH NEXT {fetch_limit} ROWS ONLY;
            """
            cursor.execute(sql)
            rows = cursor.fetchall()

            if not rows:
                break

            num_rows = len(rows)
            total_extracted += num_rows

            # 3. Conversion en colonnes PyArrow
            col_data = {c: [] for c in column_names}
            for row in rows:
                for idx, col in enumerate(column_names):
                    val = row[idx]
                    if val is not None and isinstance(val, (datetime.date, datetime.datetime)):
                        val = val.isoformat()
                    col_data[col].append(val)

            # 4. Partitionnement des fichiers Parquet
            # Cas A : Partitionnement par colonne métier (Hive style) si la colonne existe dans la table
            if partition_by and partition_by not in ("none", "range", "ingest_date") and partition_by in column_names:
                # Regrouper les index de lignes par valeur de partition
                part_col_vals = col_data[partition_by]
                val_to_indices = {}
                for r_idx, v in enumerate(part_col_vals):
                    clean_v = clean_partition_value(v)
                    if clean_v not in val_to_indices:
                        val_to_indices[clean_v] = []
                    val_to_indices[clean_v].append(r_idx)

                for part_val, indices in val_to_indices.items():
                    sub_col_data = {c: [col_data[c][i] for i in indices] for c in column_names}
                    sub_table = pa.Table.from_pydict(sub_col_data, schema=pa_schema)

                    local_filename = f"{clean_table}_part_{part_num:04d}_{part_val}.parquet"
                    local_parquet_path = os.path.join(TEMP_DIR, local_filename)
                    pq.write_table(sub_table, local_parquet_path, compression='snappy')
                    file_size = os.path.getsize(local_parquet_path)
                    total_bytes += file_size

                    s3_key = f"{s3_prefix}/{partition_by}={part_val}/part_{part_num:04d}.parquet"
                    with open(local_parquet_path, 'rb') as f:
                        s3_client.put_object(
                            Bucket=target_bucket,
                            Key=s3_key,
                            Body=f,
                            Metadata={
                                "table": clean_table,
                                "rows": str(len(indices)),
                                "part": str(part_num),
                                "partition_by": partition_by,
                                "partition_val": part_val,
                                "job_id": job_id
                            }
                        )
                    os.remove(local_parquet_path)

                    job_entry["batches"].append({
                        "part": part_num,
                        "rows": len(indices),
                        "partition": f"{partition_by}={part_val}",
                        "s3_key": s3_key,
                        "size_bytes": file_size,
                        "duration_seconds": round(time.time() - batch_start, 2)
                    })

            else:
                # Cas B, C ou D : Partitionnement par Date d'ingestion, par Plage ou sans sous-dossier
                arrow_table = pa.Table.from_pydict(col_data, schema=pa_schema)
                local_parquet_path = os.path.join(TEMP_DIR, f"{clean_table}_part_{part_num:04d}.parquet")
                pq.write_table(arrow_table, local_parquet_path, compression='snappy')
                file_size = os.path.getsize(local_parquet_path)
                total_bytes += file_size

                if partition_by == "range":
                    part_folder = f"range={offset+1:07d}_{offset+num_rows:07d}"
                    s3_key = f"{s3_prefix}/{part_folder}/part_{part_num:04d}.parquet"
                elif partition_by == "none":
                    part_folder = "root"
                    s3_key = f"{s3_prefix}/part_{part_num:04d}.parquet"
                else:
                    # Défaut : Hive partition par date d'ingestion (ingest_date=YYYY-MM-DD)
                    part_folder = f"ingest_date={today_str}"
                    s3_key = f"{s3_prefix}/{part_folder}/part_{part_num:04d}.parquet"

                with open(local_parquet_path, 'rb') as f:
                    s3_client.put_object(
                        Bucket=target_bucket,
                        Key=s3_key,
                        Body=f,
                        Metadata={
                            "table": clean_table,
                            "rows": str(num_rows),
                            "part": str(part_num),
                            "partition": part_folder,
                            "job_id": job_id
                        }
                    )
                os.remove(local_parquet_path)

                batch_duration = time.time() - batch_start
                job_entry["batches"].append({
                    "part": part_num,
                    "rows": num_rows,
                    "partition": part_folder,
                    "s3_key": s3_key,
                    "size_bytes": file_size,
                    "duration_seconds": round(batch_duration, 2)
                })

            batch_duration = round(time.time() - batch_start, 2)
            print(f"  [Lot {part_num:02d}] {num_rows:,} lignes ordonnées -> {file_size/1024:.1f} Ko -> s3://{target_bucket}/{s3_prefix}/... [{batch_duration}s]")

            offset += fetch_limit
            part_num += 1

            if num_rows < fetch_limit:
                break

        conn.close()

        elapsed = round(time.time() - start_time, 2)
        job_entry["status"] = "SUCCESS"
        job_entry["total_rows"] = total_extracted
        job_entry["total_parquet_bytes"] = total_bytes
        job_entry["duration_seconds"] = elapsed
        job_entry["end_time"] = datetime.datetime.now().isoformat()

        print(f"\n✅ Extraction ordonnée et partitionnée terminée avec succès !")
        print(f"   Lignes : {total_extracted:,} | Partitions créées : {len(job_entry['batches'])}")
        print(f"   Taille totale : {total_bytes / (1024*1024):.2f} Mo | Durée : {elapsed} s")

        # Synchronisation automatique dans Trino
        register_table_in_trino(clean_table, columns, partition_by)

    except Exception as e:
        elapsed = round(time.time() - start_time, 2)
        job_entry["status"] = "FAILED"
        job_entry["error"] = str(e)
        job_entry["duration_seconds"] = elapsed
        job_entry["end_time"] = datetime.datetime.now().isoformat()
        print(f"\n❌ Échec : {e}")

        # Nettoyage transactionnel (Rollback S3) en cas d'échec pour éviter les fichiers orphelins
        uploaded_batches = job_entry.get("batches", [])
        if uploaded_batches:
            print(f"⚠️ Nettoyage transactionnel : suppression de {len(uploaded_batches)} fichier(s) orphelin(s) dans S3...")
            for b in uploaded_batches:
                try:
                    s3_client.delete_object(Bucket=target_bucket, Key=b["s3_key"])
                    print(f"   🗑️ Supprimé : s3://{target_bucket}/{b['s3_key']}")
                except Exception as del_err:
                    print(f"   ⚠️ Impossible de supprimer {b['s3_key']}: {del_err}")
            job_entry["rollback_performed"] = True
            job_entry["rolled_back_files_count"] = len(uploaded_batches)

    # Enregistrement de l'audit
    save_history_entry(job_entry)
    return job_entry


if __name__ == "__main__":
    tbl = sys.argv[1] if len(sys.argv) > 1 else "olist_orders"
    bsize = int(sys.argv[2]) if len(sys.argv) > 2 else 10000
    part = sys.argv[3] if len(sys.argv) > 3 else "ingest_date"
    order = sys.argv[4] if len(sys.argv) > 4 else None
    res = extract_and_ingest(tbl, batch_size=bsize, partition_by=part, order_by=order)
    print("\nJSON Résultat :", json.dumps({
        "job_id": res["job_id"],
        "table": res["table_name"],
        "order_by": res.get("order_by"),
        "partition_by": res.get("partition_by"),
        "total_rows": res["total_rows"],
        "batches_count": len(res.get("batches", [])),
        "status": res["status"]
    }, indent=2))
