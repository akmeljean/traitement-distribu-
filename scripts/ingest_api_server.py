"""
Serveur API HTTP pour le Service d'Ingestion & Pipeline ETL
Écoute sur le port 5005 (accessible depuis host et host.docker.internal).
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.parse
import os
import io
import pyarrow.parquet as pq

# Importe les fonctions du service d'ingestion
from ingest_service import (
    extract_and_ingest,
    load_history,
    get_s3_client,
    S3_BUCKET
)

PORT = int(os.environ.get("PORT", 5005))


class IngestionRequestHandler(BaseHTTPRequestHandler):

    def _set_headers(self, status=200, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers(200)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query_params = urllib.parse.parse_qs(parsed.query)

        # 0. Healthcheck pour Docker & supervision
        if path == "/health" or path == "/api/health":
            self._set_headers(200)
            self.wfile.write(json.dumps({"status": "UP", "service": "ingestion-service"}, ensure_ascii=False).encode('utf-8'))
            return

        # 1. Historique des jobs
        if path == "/api/ingestion/history":
            history = load_history()
            self._set_headers(200)
            self.wfile.write(json.dumps(history, ensure_ascii=False).encode('utf-8'))

        # 2. Liste des fichiers Parquet dans Ceph S3
        elif path == "/api/ingestion/s3-files":
            prefix = query_params.get("prefix", ["datalake/"])[0]
            bucket = query_params.get("bucket", [S3_BUCKET])[0]
            try:
                s3 = get_s3_client()
                objs = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
                files = []
                for o in objs.get('Contents', []):
                    files.append({
                        "key": o["Key"],
                        "size_bytes": o["Size"],
                        "size_kb": round(o["Size"] / 1024, 1),
                        "last_modified": o["LastModified"].isoformat()
                    })
                self._set_headers(200)
                self.wfile.write(json.dumps({"bucket": bucket, "files": files}, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self._set_headers(500)
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

        # 3. Aperçu d'un fichier Parquet dans Ceph S3
        elif path == "/api/ingestion/preview-parquet":
            key = query_params.get("key", [None])[0]
            bucket = query_params.get("bucket", [S3_BUCKET])[0]
            if not key:
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": "Paramètre 'key' obligatoire"}).encode('utf-8'))
                return
            try:
                s3 = get_s3_client()
                res = s3.get_object(Bucket=bucket, Key=key)
                buffer = io.BytesIO(res['Body'].read())
                table = pq.read_table(buffer)
                
                rows_preview = []
                num_preview = min(10, table.num_rows)
                for i in range(num_preview):
                    row = {col: table[col][i].as_py() for col in table.column_names}
                    rows_preview.append(row)

                self._set_headers(200)
                self.wfile.write(json.dumps({
                    "key": key,
                    "num_rows_total": table.num_rows,
                    "num_columns": len(table.column_names),
                    "columns": table.column_names,
                    "preview_rows": rows_preview
                }, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self._set_headers(500)
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

        # Statut du service d'ingestion
        elif path == "/api/ingestion/status":
            self._set_headers(200)
            self.wfile.write(json.dumps({"service": "Ingestion ETL Service", "status": "UP", "port": PORT}).encode('utf-8'))

        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": f"Route introuvable : {path}"}).encode('utf-8'))

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/ingestion/extract":
            content_length = int(self.headers.get('Content-Length', 0))
            body_bytes = self.rfile.read(content_length)
            try:
                payload = json.loads(body_bytes.decode('utf-8'))
                table_name = payload.get("tableName")
                batch_size = int(payload.get("batchSize", 10000))
                bucket = payload.get("targetBucket", S3_BUCKET)
                s3_prefix = payload.get("s3Prefix")
                order_by = payload.get("orderBy")
                partition_by = payload.get("partitionBy", "ingest_date")

                if not table_name:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({"error": "Le champ 'tableName' est obligatoire"}).encode('utf-8'))
                    return

                # Exécute l'extraction ordonnée par lots, partitionnement Hive et téléversement Ceph S3
                result = extract_and_ingest(
                    table_name,
                    batch_size=batch_size,
                    target_bucket=bucket,
                    s3_prefix=s3_prefix,
                    order_by=order_by,
                    partition_by=partition_by
                )
                self._set_headers(200)
                self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self._set_headers(500)
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": f"Route introuvable : {path}"}).encode('utf-8'))


def run_server():
    server_address = ('0.0.0.0', PORT)
    httpd = HTTPServer(server_address, IngestionRequestHandler)
    print(f"🚀 Serveur Ingestion ETL démarré sur http://0.0.0.0:{PORT} (port {PORT})")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur d'ingestion.")
        httpd.server_close()


if __name__ == "__main__":
    run_server()
