#!/usr/bin/env python3
"""
Script de sauvegarde automatisée du Metastore PostgreSQL (Disaster Recovery).
Exécute pg_dump, compresse avec gzip et uploade le dump dans Ceph S3 (storage-bucket/backups/postgres/).
Gère également une politique de rétention (conserve les 7 dernières sauvegardes).
"""

import os
import sys
import shutil
import subprocess
import datetime
import boto3
from botocore.client import Config

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "app_db")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres_password")

CEPH_ENDPOINT = os.getenv("CEPH_S3_ENDPOINT", "http://localhost:8000")
CEPH_ACCESS_KEY = os.getenv("CEPH_ACCESS_KEY", "cephadmin")
CEPH_SECRET_KEY = os.getenv("CEPH_SECRET_KEY", "cephpassword")
CEPH_BUCKET = os.getenv("CEPH_BUCKET", "storage-bucket")

def run_backup():
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"postgres_metastore_{timestamp}.sql.gz"
    local_path = os.path.join(os.getenv("TEMP", "/tmp"), backup_filename)

    print(f"[{datetime.datetime.now()}] [1/4] Démarrage du dump PostgreSQL ({POSTGRES_DB})...")
    
    env = os.environ.copy()
    env["PGPASSWORD"] = POSTGRES_PASSWORD

    import gzip
    raw_sql_path = local_path.replace(".sql.gz", ".sql")
    
    if shutil.which("pg_dump"):
        cmd_raw = f'pg_dump -h {POSTGRES_HOST} -p {POSTGRES_PORT} -U {POSTGRES_USER} -d {POSTGRES_DB} --clean --if-exists > "{raw_sql_path}"'
    else:
        cmd_raw = f'docker exec postgres pg_dump -U {POSTGRES_USER} -d {POSTGRES_DB} --clean --if-exists > "{raw_sql_path}"'

    try:
        subprocess.run(cmd_raw, shell=True, env=env, check=True)
        with open(raw_sql_path, 'rb') as f_in, gzip.open(local_path, 'wb') as f_out:
            shutil.copyfileobj(f_in, f_out)
        if os.path.exists(raw_sql_path):
            os.remove(raw_sql_path)
    except Exception as e:
        print(f"❌ Erreur lors du dump PostgreSQL: {e}")
        return False

    size_bytes = os.path.getsize(local_path)
    size_kb = size_bytes / 1024
    print(f"[{datetime.datetime.now()}] [2/4] Dump compressé généré: {backup_filename} ({size_kb:.2f} Ko)")

    # 3. Upload vers Ceph S3
    print(f"[{datetime.datetime.now()}] [3/4] Envoi vers Ceph S3 ({CEPH_ENDPOINT}/{CEPH_BUCKET})...")
    s3 = boto3.client(
        's3',
        endpoint_url=CEPH_ENDPOINT,
        aws_access_key_id=CEPH_ACCESS_KEY,
        aws_secret_access_key=CEPH_SECRET_KEY,
        config=Config(signature_version='s3v4')
    )

    s3_key = f"backups/postgres/{backup_filename}"
    try:
        s3.upload_file(local_path, CEPH_BUCKET, s3_key)
        print(f"✅ Sauvegarde uploadée avec succès sur s3://{CEPH_BUCKET}/{s3_key}")
    except Exception as e:
        print(f"❌ Erreur upload Ceph S3: {e}")
        return False
    finally:
        if os.path.exists(local_path):
            os.remove(local_path)

    # 4. Politique de rétention (Garder les 7 derniers backups)
    print(f"[{datetime.datetime.now()}] [4/4] Application de la politique de rétention (7 jours)...")
    try:
        res = s3.list_objects_v2(Bucket=CEPH_BUCKET, Prefix="backups/postgres/")
        if 'Contents' in res:
            backups = sorted(res['Contents'], key=lambda x: x['LastModified'], reverse=True)
            if len(backups) > 7:
                for old in backups[7:]:
                    s3.delete_object(Bucket=CEPH_BUCKET, Key=old['Key'])
                    print(f"🧹 Ancien backup purgé: {old['Key']}")
    except Exception as e:
        print(f"Notice: Rétention S3: {e}")

    print(f"[{datetime.datetime.now()}] 🎉 Sauvegarde Metastore terminée avec succès.")
    return True

if __name__ == "__main__":
    success = run_backup()
    sys.exit(0 if success else 1)
