"""
Charge les données H&M (articles, customers, transactions) dans SQL Server.
Utilise pyodbc avec chargement par batch pour gérer les gros fichiers.
"""
import pyodbc
import csv
import os
import time

# ─── Connexion SQL Server ──────────────────────────────────────────────────────
CONN_STR = (
    "DRIVER={SQL Server};"
    "SERVER=localhost,1433;"
    "DATABASE=app_db;"
    "UID=sa;"
    "PWD=YourStrong@Passw0rd;"
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "h_and_m")
BATCH_SIZE = 1000


def connect():
    for attempt in range(5):
        try:
            conn = pyodbc.connect(CONN_STR, timeout=10)
            conn.autocommit = False
            print("✅ Connecté à SQL Server")
            return conn
        except Exception as e:
            print(f"  Tentative {attempt+1}/5 échouée : {e}")
            time.sleep(3)
    raise RuntimeError("Impossible de se connecter à SQL Server")


# ─── Création des tables ───────────────────────────────────────────────────────
def create_tables(cursor):
    print("\n📋 Création des tables H&M...")

    cursor.execute("IF OBJECT_ID('dbo.hm_articles', 'U') IS NOT NULL DROP TABLE dbo.hm_articles")
    cursor.execute("""
        CREATE TABLE dbo.hm_articles (
            article_id              BIGINT PRIMARY KEY,
            product_code            BIGINT,
            prod_name               NVARCHAR(500),
            product_type_no         INT,
            product_type_name       NVARCHAR(200),
            product_group_name      NVARCHAR(200),
            graphical_appearance_no BIGINT,
            graphical_appearance_name NVARCHAR(200),
            colour_group_code       INT,
            colour_group_name       NVARCHAR(200),
            perceived_colour_value_id INT,
            perceived_colour_value_name NVARCHAR(200),
            perceived_colour_master_id INT,
            perceived_colour_master_name NVARCHAR(200),
            department_no           INT,
            department_name         NVARCHAR(200),
            index_code              NVARCHAR(10),
            index_name              NVARCHAR(200),
            index_group_no          INT,
            index_group_name        NVARCHAR(200),
            section_no              INT,
            section_name            NVARCHAR(200),
            garment_group_no        INT,
            garment_group_name      NVARCHAR(200),
            detail_desc             NVARCHAR(MAX)
        )
    """)
    print("  ✓ Table hm_articles créée")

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
    print("  ✓ Table hm_customers créée")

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
    cursor.execute("CREATE INDEX IX_trans_article ON dbo.hm_transactions(article_id)")
    print("  ✓ Table hm_transactions créée (avec index)")


# ─── Chargement articles ───────────────────────────────────────────────────────
def load_articles(cursor):
    path = os.path.join(DATA_DIR, "articles.csv")
    if not os.path.exists(path):
        print(f"⚠️  {path} introuvable, ignoré")
        return

    print(f"\n📦 Chargement articles.csv...")
    sql = """
        INSERT INTO dbo.hm_articles VALUES (
            ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
        )
    """
    total = 0
    batch = []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append((
                int(row["article_id"]) if row["article_id"] else None,
                int(row["product_code"]) if row["product_code"] else None,
                row["prod_name"],
                int(row["product_type_no"]) if row["product_type_no"] else None,
                row["product_type_name"],
                row["product_group_name"],
                int(row["graphical_appearance_no"]) if row["graphical_appearance_no"] else None,
                row["graphical_appearance_name"],
                int(row["colour_group_code"]) if row["colour_group_code"] else None,
                row["colour_group_name"],
                int(row["perceived_colour_value_id"]) if row["perceived_colour_value_id"] else None,
                row["perceived_colour_value_name"],
                int(row["perceived_colour_master_id"]) if row["perceived_colour_master_id"] else None,
                row["perceived_colour_master_name"],
                int(row["department_no"]) if row["department_no"] else None,
                row["department_name"],
                row["index_code"],
                row["index_name"],
                int(row["index_group_no"]) if row["index_group_no"] else None,
                row["index_group_name"],
                int(row["section_no"]) if row["section_no"] else None,
                row["section_name"],
                int(row["garment_group_no"]) if row["garment_group_no"] else None,
                row["garment_group_name"],
                row["detail_desc"],
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
                print(f"  ... {total} articles insérés", end="\r")

    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)

    print(f"  ✅ {total} articles insérés au total")


# ─── Chargement customers ──────────────────────────────────────────────────────
def load_customers(cursor):
    path = os.path.join(DATA_DIR, "customers.csv")
    if not os.path.exists(path):
        print(f"⚠️  {path} introuvable, ignoré")
        return

    print(f"\n👥 Chargement customers.csv...")
    sql = "INSERT INTO dbo.hm_customers VALUES (?,?,?,?,?,?,?)"
    total = 0
    batch = []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append((
                row["customer_id"],
                float(row["FN"]) if row.get("FN") else None,
                float(row["Active"]) if row.get("Active") else None,
                row.get("club_member_status"),
                row.get("fashion_news_frequency"),
                float(row["age"]) if row.get("age") else None,
                row.get("postal_code"),
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
                if total % 50000 == 0:
                    print(f"  ... {total:,} customers insérés")

    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)

    print(f"  ✅ {total:,} customers insérés au total")


# ─── Chargement transactions ───────────────────────────────────────────────────
def load_transactions(cursor):
    path = os.path.join(DATA_DIR, "transactions_train.csv")
    if not os.path.exists(path):
        print(f"⚠️  {path} introuvable — encore en cours d'extraction?")
        return

    print(f"\n💳 Chargement transactions_train.csv (peut prendre plusieurs minutes)...")
    sql = "INSERT INTO dbo.hm_transactions (t_dat, customer_id, article_id, price, sales_channel_id) VALUES (?,?,?,?,?)"
    total = 0
    batch = []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append((
                row["t_dat"],
                row["customer_id"],
                int(row["article_id"]) if row["article_id"] else None,
                float(row["price"]) if row["price"] else None,
                int(row["sales_channel_id"]) if row["sales_channel_id"] else None,
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
                if total % 100000 == 0:
                    print(f"  ... {total:,} transactions insérées")

    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)

    print(f"  ✅ {total:,} transactions insérées au total")


# ─── Résumé final ──────────────────────────────────────────────────────────────
def print_summary(cursor):
    print("\n📊 Résumé des données chargées :")
    for table in ["hm_articles", "hm_customers", "hm_transactions"]:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM dbo.{table}")
            count = cursor.fetchone()[0]
            print(f"  {table}: {count:,} lignes")
        except Exception as e:
            print(f"  {table}: erreur — {e}")


# ─── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    start = time.time()
    conn = connect()
    cursor = conn.cursor()

    create_tables(cursor)
    conn.commit()

    load_articles(cursor)
    load_customers(cursor)
    load_transactions(cursor)

    print_summary(cursor)

    elapsed = time.time() - start
    print(f"\n⏱️  Terminé en {elapsed:.0f} secondes")
    cursor.close()
    conn.close()
