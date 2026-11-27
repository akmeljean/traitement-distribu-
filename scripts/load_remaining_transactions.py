"""
Script de chargement par blocs de la suite des transactions H&M (lignes 17 000 001 à la fin).
Découpe en morceaux de ~7,5M lignes pour éviter tout dépassement de mémoire dans Docker.
"""
import subprocess
import os
import time

SRC_CSV = r"c:\projet_stockage_distibuer\data\h_and_m\transactions_train.csv"
CHUNK_DIR = r"c:\projet_stockage_distibuer\data\h_and_m"


def sqlcmd(sql, timeout=1200):
    cmd = [
        "docker", "exec", "sqlserver",
        "/opt/mssql-tools18/bin/sqlcmd",
        "-S", "localhost", "-U", "sa", "-P", "YourStrong@Passw0rd",
        "-C", "-d", "app_db", "-Q", sql
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return res.returncode, res.stdout, res.stderr


def get_current_count():
    sql = "SELECT SUM(p.rows) FROM sys.tables t JOIN sys.partitions p ON t.object_id = p.object_id WHERE t.name = 'hm_transactions' AND p.index_id IN (0,1);"
    rc, out, err = sqlcmd(sql)
    if rc == 0:
        lines = [l.strip() for l in out.strip().split("\n") if l.strip() and not l.strip().startswith("-") and not l.strip().startswith("(")]
        for line in lines:
            try:
                return int(line)
            except:
                pass
    return -1


def process_remaining():
    start_time = time.time()
    initial_count = get_current_count()
    print(f"Lignes actuellement en base: {initial_count:,}")

    # Le curseur de départ dans le fichier CSV : on saute les 17 000 000 premières lignes
    # (ligne 1 = header, lignes 2 à 17 000 000 = 16 999 999 données déjà insérées)
    skip_lines = 17000000
    chunk_size = 7500000
    
    chunk_index = 2
    chunk_file = os.path.join(CHUNK_DIR, f"trans_part{chunk_index}.csv")
    
    with open(SRC_CSV, "r", encoding="utf-8") as f_in:
        print(f"Avancement jusqu'à la ligne {skip_lines:,}...")
        for _ in range(skip_lines):
            f_in.readline()
        print("Point de reprise atteint.")

        more_data = True
        while more_data:
            print(f"\n--- Génération du morceau trans_part{chunk_index}.csv ({chunk_size:,} lignes max) ---")
            lines_in_chunk = 0
            with open(chunk_file, "w", encoding="utf-8") as f_out:
                for _ in range(chunk_size):
                    line = f_in.readline()
                    if not line:
                        more_data = False
                        break
                    f_out.write(line)
                    lines_in_chunk += 1
            
            if lines_in_chunk == 0:
                print("Plus aucune ligne à traiter.")
                break
                
            print(f"Morceau {chunk_index} créé ({lines_in_chunk:,} lignes). Copie vers Docker...")
            # Copie dans le conteneur
            subprocess.run(["docker", "cp", chunk_file, "sqlserver:/tmp/chunk.csv"], check=True)
            # Suppression du fichier temporaire local pour libérer l'espace
            os.remove(chunk_file)
            
            print("Exécution de BULK INSERT dans SQL Server...")
            sql = """
            BULK INSERT dbo.hm_transactions
            FROM '/tmp/chunk.csv'
            WITH (
                FORMAT = 'CSV',
                FIRSTROW = 1,
                TABLOCK,
                BATCHSIZE = 500000
            );
            """
            rc, out, err = sqlcmd(sql)
            if rc != 0:
                print(f"Erreur SQL: {err}")
                break
            
            # Suppression du fichier temporaire dans le conteneur
            subprocess.run(["docker", "exec", "-u", "0", "sqlserver", "rm", "-f", "/tmp/chunk.csv"], check=True)
            
            cnt = get_current_count()
            print(f"✅ Morceau {chunk_index} inséré avec succès ! Total en base: {cnt:,}")
            chunk_index += 1

    final_count = get_current_count()
    elapsed = time.time() - start_time
    print(f"\n=== TERMINÉ en {elapsed/60:.1f} minutes ===")
    print(f"Total final hm_transactions: {final_count:,} lignes")


if __name__ == "__main__":
    process_remaining()
