import pyodbc
from ingest_service import SQL_CONN_STR, get_table_structure, register_table_in_trino, execute_trino_sql

print("Création du schéma ceph.datalake...")
execute_trino_sql("CREATE SCHEMA IF NOT EXISTS ceph.datalake WITH (location = 's3://storage-bucket/datalake/')")
print("Schéma datalake prêt.")

tables = [
    ("olist_orders", "order_status"),
    ("olist_products", "ingest_date"),
    ("olist_order_payments", "none"),
    ("olist_customers", "none")
]

conn = pyodbc.connect(SQL_CONN_STR)
cursor = conn.cursor()

for t, part in tables:
    struct = get_table_structure(cursor, t)
    print(f"Synchronisation de {t} avec partition {part}...")
    register_table_in_trino(t, struct, part)
    print(f"Table {t} enregistrée.")

conn.close()
print("Synchronisation terminée avec succès !")
