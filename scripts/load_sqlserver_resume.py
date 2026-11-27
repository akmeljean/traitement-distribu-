"""
Reprend le chargement H&M depuis customers et transactions.
hm_articles est déjà chargé (105 542 lignes) - on ne le retouche pas.
"""
import pyodbc
import csv
import os
import time

CONN_STR = (
    "DRIVER={SQL Server};"
    "SERVER=localhost,1433;"
    "DATABASE=app_db;"
    "UID=sa;"
    "PWD=YourStrong@Passw0rd;"
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "h_and_m")
BATCH_SIZE = 2000  # batch plus grand pour aller plus vite


def connect():
    for attempt in range(5):
        try:
            conn = pyodbc.connect(CONN_STR, timeout=10)
            conn.autocommit = False
            print("Connecte a SQL Server")
            return conn
        except Exception as e:
            print(f"Tentative {attempt+1}/5 echouee : {e}")
            time.sleep(3)
    raise RuntimeError("Impossible de se connecter a SQL Server")


def fix_customers_table(cursor):
    """Recrée hm_customers avec postal_code plus grand."""
    print("\nRecreation de hm_customers (postal_code NVARCHAR(100))...")
    cursor.execute("IF OBJECT_ID('dbo.hm_customers', 'U') IS NOT NULL DROP TABLE dbo.hm_customers")
    cursor.execute("""
        CREATE TABLE dbo.hm_customers (
            customer_id             NVARCHAR(100) PRIMARY KEY,
            FN                      FLOAT,
            Active                  FLOAT,
            club_member_status      NVARCHAR(50),
            fashion_news_frequency  NVARCHAR(50),
            age                     FLOAT,
            postal_code             NVARCHAR(100)
        )
    """)
    cursor.connection.commit()
    print("  Table hm_customers recree OK")


def fix_transactions_table(cursor):
    """Recrée hm_transactions."""
    print("\nRecreation de hm_transactions...")
    cursor.execute("IF OBJECT_ID('dbo.hm_transactions', 'U') IS NOT NULL DROP TABLE dbo.hm_transactions")
    cursor.execute("""
        CREATE TABLE dbo.hm_transactions (
            id                      BIGINT IDENTITY(1,1) PRIMARY KEY,
            t_dat                   DATE,
            customer_id             NVARCHAR(100),
            article_id              BIGINT,
            price                   FLOAT,
            sales_channel_id        INT
        )
    """)
    cursor.execute("CREATE INDEX IX_trans_customer ON dbo.hm_transactions(customer_id)")
    cursor.execute("CREATE INDEX IX_trans_article  ON dbo.hm_transactions(article_id)")
    cursor.connection.commit()
    print("  Table hm_transactions recree OK")


def load_customers(cursor):
    path = os.path.join(DATA_DIR, "customers.csv")
    print(f"\nChargement customers.csv...")
    sql = "INSERT INTO dbo.hm_customers VALUES (?,?,?,?,?,?,?)"
    total = 0
    batch = []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append((
                row["customer_id"],
                float(row["FN"])     if row.get("FN")     and row["FN"]     != "" else None,
                float(row["Active"]) if row.get("Active") and row["Active"] != "" else None,
                row.get("club_member_status")   or None,
                row.get("fashion_news_frequency") or None,
                float(row["age"])    if row.get("age")    and row["age"]    != "" else None,
                (row.get("postal_code") or None),
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
                if total % 100000 == 0:
                    print(f"  ... {total:,} customers inseres")
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  DONE: {total:,} customers inseres")


def load_transactions(cursor):
    path = os.path.join(DATA_DIR, "transactions_train.csv")
    print(f"\nChargement transactions_train.csv (tres long ~31M lignes)...")
    sql = """INSERT INTO dbo.hm_transactions
             (t_dat, customer_id, article_id, price, sales_channel_id)
             VALUES (?,?,?,?,?)"""
    total = 0
    batch = []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append((
                row["t_dat"],
                row["customer_id"],
                int(row["article_id"])        if row["article_id"]        else None,
                float(row["price"])           if row["price"]             else None,
                int(row["sales_channel_id"])  if row["sales_channel_id"]  else None,
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
                if total % 500000 == 0:
                    print(f"  ... {total:,} transactions inseres")
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  DONE: {total:,} transactions inseres")


def print_summary(cursor):
    print("\n=== RESUME FINAL ===")
    for table in ["hm_articles", "hm_customers", "hm_transactions"]:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM dbo.{table}")
            count = cursor.fetchone()[0]
            print(f"  {table}: {count:,} lignes")
        except Exception as e:
            print(f"  {table}: erreur - {e}")


if __name__ == "__main__":
    start = time.time()
    conn = connect()
    cursor = conn.cursor()

    fix_customers_table(cursor)
    fix_transactions_table(cursor)

    load_customers(cursor)
    load_transactions(cursor)

    print_summary(cursor)

    elapsed = time.time() - start
    print(f"\nTermine en {elapsed:.0f} secondes ({elapsed/60:.1f} minutes)")
    cursor.close()
    conn.close()
