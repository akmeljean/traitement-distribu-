"""
Chargement complet du dataset Olist dans SQL Server (app_db).
Gère le typage, les valeurs NULL, et les textes multilignes (reviews).
"""
import pyodbc
import csv
import os
import time

DATA_DIR = r"c:\projet_stockage_distibuer\data\olist"
CONN_STR = (
    "DRIVER={SQL Server};"
    "SERVER=localhost,1433;"
    "DATABASE=app_db;"
    "UID=sa;"
    "PWD=YourStrong@Passw0rd;"
)

BATCH_SIZE = 5000


def clean_val(val):
    if val is None:
        return None
    val_str = str(val).strip()
    return val_str if val_str != "" else None


def to_int(val):
    v = clean_val(val)
    if v is None:
        return None
    try:
        return int(float(v))
    except:
        return None


def to_float(val):
    v = clean_val(val)
    if v is None:
        return None
    try:
        return float(v)
    except:
        return None


def create_schema(cursor):
    print("Creation des tables Olist dans SQL Server...")

    tables_ddl = [
        """
        IF OBJECT_ID('dbo.olist_customers', 'U') IS NOT NULL DROP TABLE dbo.olist_customers;
        CREATE TABLE dbo.olist_customers (
            customer_id VARCHAR(50) PRIMARY KEY,
            customer_unique_id VARCHAR(50),
            customer_zip_code_prefix INT,
            customer_city NVARCHAR(100),
            customer_state NVARCHAR(10)
        );
        """,
        """
        IF OBJECT_ID('dbo.olist_orders', 'U') IS NOT NULL DROP TABLE dbo.olist_orders;
        CREATE TABLE dbo.olist_orders (
            order_id VARCHAR(50) PRIMARY KEY,
            customer_id VARCHAR(50),
            order_status VARCHAR(50),
            order_purchase_timestamp DATETIME2,
            order_approved_at DATETIME2,
            order_delivered_carrier_date DATETIME2,
            order_delivered_customer_date DATETIME2,
            order_estimated_delivery_date DATETIME2
        );
        CREATE INDEX IX_orders_customer ON dbo.olist_orders(customer_id);
        """,
        """
        IF OBJECT_ID('dbo.olist_order_items', 'U') IS NOT NULL DROP TABLE dbo.olist_order_items;
        CREATE TABLE dbo.olist_order_items (
            order_id VARCHAR(50),
            order_item_id INT,
            product_id VARCHAR(50),
            seller_id VARCHAR(50),
            shipping_limit_date DATETIME2,
            price FLOAT,
            freight_value FLOAT
        );
        CREATE INDEX IX_items_order ON dbo.olist_order_items(order_id);
        CREATE INDEX IX_items_product ON dbo.olist_order_items(product_id);
        CREATE INDEX IX_items_seller ON dbo.olist_order_items(seller_id);
        """,
        """
        IF OBJECT_ID('dbo.olist_order_payments', 'U') IS NOT NULL DROP TABLE dbo.olist_order_payments;
        CREATE TABLE dbo.olist_order_payments (
            order_id VARCHAR(50),
            payment_sequential INT,
            payment_type VARCHAR(50),
            payment_installments INT,
            payment_value FLOAT
        );
        CREATE INDEX IX_payments_order ON dbo.olist_order_payments(order_id);
        """,
        """
        IF OBJECT_ID('dbo.olist_order_reviews', 'U') IS NOT NULL DROP TABLE dbo.olist_order_reviews;
        CREATE TABLE dbo.olist_order_reviews (
            review_id VARCHAR(50),
            order_id VARCHAR(50),
            review_score INT,
            review_comment_title NVARCHAR(MAX),
            review_comment_message NVARCHAR(MAX),
            review_creation_date DATETIME2,
            review_answer_timestamp DATETIME2
        );
        CREATE INDEX IX_reviews_order ON dbo.olist_order_reviews(order_id);
        """,
        """
        IF OBJECT_ID('dbo.olist_products', 'U') IS NOT NULL DROP TABLE dbo.olist_products;
        CREATE TABLE dbo.olist_products (
            product_id VARCHAR(50) PRIMARY KEY,
            product_category_name NVARCHAR(100),
            product_name_lenght INT,
            product_description_lenght INT,
            product_photos_qty INT,
            product_weight_g INT,
            product_length_cm INT,
            product_height_cm INT,
            product_width_cm INT
        );
        """,
        """
        IF OBJECT_ID('dbo.olist_sellers', 'U') IS NOT NULL DROP TABLE dbo.olist_sellers;
        CREATE TABLE dbo.olist_sellers (
            seller_id VARCHAR(50) PRIMARY KEY,
            seller_zip_code_prefix INT,
            seller_city NVARCHAR(100),
            seller_state NVARCHAR(10)
        );
        """,
        """
        IF OBJECT_ID('dbo.olist_geolocation', 'U') IS NOT NULL DROP TABLE dbo.olist_geolocation;
        CREATE TABLE dbo.olist_geolocation (
            geolocation_zip_code_prefix INT,
            geolocation_lat FLOAT,
            geolocation_lng FLOAT,
            geolocation_city NVARCHAR(100),
            geolocation_state NVARCHAR(10)
        );
        CREATE INDEX IX_geo_zip ON dbo.olist_geolocation(geolocation_zip_code_prefix);
        """,
        """
        IF OBJECT_ID('dbo.product_category_name_translation', 'U') IS NOT NULL DROP TABLE dbo.product_category_name_translation;
        CREATE TABLE dbo.product_category_name_translation (
            product_category_name NVARCHAR(100),
            product_category_name_english NVARCHAR(100)
        );
        """
    ]

    for ddl in tables_ddl:
        cursor.execute(ddl)
    cursor.connection.commit()
    print("Tables creees avec succes.")


def load_customers(cursor):
    path = os.path.join(DATA_DIR, "olist_customers_dataset.csv")
    print("\nChargement olist_customers...")
    sql = "INSERT INTO dbo.olist_customers VALUES (?, ?, ?, ?, ?)"
    batch = []
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            batch.append((
                clean_val(r["customer_id"]),
                clean_val(r["customer_unique_id"]),
                to_int(r["customer_zip_code_prefix"]),
                clean_val(r["customer_city"]),
                clean_val(r["customer_state"])
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  OK: {total:,} clients inseres")


def load_orders(cursor):
    path = os.path.join(DATA_DIR, "olist_orders_dataset.csv")
    print("\nChargement olist_orders...")
    sql = "INSERT INTO dbo.olist_orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
    batch = []
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            batch.append((
                clean_val(r["order_id"]),
                clean_val(r["customer_id"]),
                clean_val(r["order_status"]),
                clean_val(r["order_purchase_timestamp"]),
                clean_val(r["order_approved_at"]),
                clean_val(r["order_delivered_carrier_date"]),
                clean_val(r["order_delivered_customer_date"]),
                clean_val(r["order_estimated_delivery_date"])
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  OK: {total:,} commandes inserees")


def load_order_items(cursor):
    path = os.path.join(DATA_DIR, "olist_order_items_dataset.csv")
    print("\nChargement olist_order_items...")
    sql = "INSERT INTO dbo.olist_order_items VALUES (?, ?, ?, ?, ?, ?, ?)"
    batch = []
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            batch.append((
                clean_val(r["order_id"]),
                to_int(r["order_item_id"]),
                clean_val(r["product_id"]),
                clean_val(r["seller_id"]),
                clean_val(r["shipping_limit_date"]),
                to_float(r["price"]),
                to_float(r["freight_value"])
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  OK: {total:,} articles de commandes inseres")


def load_order_payments(cursor):
    path = os.path.join(DATA_DIR, "olist_order_payments_dataset.csv")
    print("\nChargement olist_order_payments...")
    sql = "INSERT INTO dbo.olist_order_payments VALUES (?, ?, ?, ?, ?)"
    batch = []
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            batch.append((
                clean_val(r["order_id"]),
                to_int(r["payment_sequential"]),
                clean_val(r["payment_type"]),
                to_int(r["payment_installments"]),
                to_float(r["payment_value"])
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  OK: {total:,} paiements inseres")


def load_order_reviews(cursor):
    path = os.path.join(DATA_DIR, "olist_order_reviews_dataset.csv")
    print("\nChargement olist_order_reviews...")
    sql = "INSERT INTO dbo.olist_order_reviews VALUES (?, ?, ?, ?, ?, ?, ?)"
    batch = []
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            batch.append((
                clean_val(r["review_id"]),
                clean_val(r["order_id"]),
                to_int(r["review_score"]),
                clean_val(r["review_comment_title"]),
                clean_val(r["review_comment_message"]),
                clean_val(r["review_creation_date"]),
                clean_val(r["review_answer_timestamp"])
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  OK: {total:,} avis inseres")


def load_products(cursor):
    path = os.path.join(DATA_DIR, "olist_products_dataset.csv")
    print("\nChargement olist_products...")
    sql = "INSERT INTO dbo.olist_products VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
    batch = []
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            batch.append((
                clean_val(r["product_id"]),
                clean_val(r["product_category_name"]),
                to_int(r["product_name_lenght"]),
                to_int(r["product_description_lenght"]),
                to_int(r["product_photos_qty"]),
                to_int(r["product_weight_g"]),
                to_int(r["product_length_cm"]),
                to_int(r["product_height_cm"]),
                to_int(r["product_width_cm"])
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  OK: {total:,} produits inseres")


def load_sellers(cursor):
    path = os.path.join(DATA_DIR, "olist_sellers_dataset.csv")
    print("\nChargement olist_sellers...")
    sql = "INSERT INTO dbo.olist_sellers VALUES (?, ?, ?, ?)"
    batch = []
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            batch.append((
                clean_val(r["seller_id"]),
                to_int(r["seller_zip_code_prefix"]),
                clean_val(r["seller_city"]),
                clean_val(r["seller_state"])
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  OK: {total:,} vendeurs inseres")


def load_translations(cursor):
    path = os.path.join(DATA_DIR, "product_category_name_translation.csv")
    print("\nChargement product_category_name_translation...")
    sql = "INSERT INTO dbo.product_category_name_translation VALUES (?, ?)"
    batch = []
    total = 0
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for r in reader:
            # Gère les clés avec ou sans BOM
            cat_name = r.get("product_category_name") or r.get("\ufeffproduct_category_name")
            cat_en = r.get("product_category_name_english")
            batch.append((clean_val(cat_name), clean_val(cat_en)))
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  OK: {total:,} traductions inserees")


def load_geolocation(cursor):
    path = os.path.join(DATA_DIR, "olist_geolocation_dataset.csv")
    print("\nChargement olist_geolocation (~1M lignes)...")
    sql = "INSERT INTO dbo.olist_geolocation VALUES (?, ?, ?, ?, ?)"
    batch = []
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            batch.append((
                to_int(r["geolocation_zip_code_prefix"]),
                to_float(r["geolocation_lat"]),
                to_float(r["geolocation_lng"]),
                clean_val(r["geolocation_city"]),
                clean_val(r["geolocation_state"])
            ))
            if len(batch) >= BATCH_SIZE:
                cursor.executemany(sql, batch)
                cursor.connection.commit()
                total += len(batch)
                batch = []
                if total % 100000 == 0:
                    print(f"  ... {total:,} coordonnees inserees")
    if batch:
        cursor.executemany(sql, batch)
        cursor.connection.commit()
        total += len(batch)
    print(f"  OK: {total:,} coordonnees inserees au total")


def print_summary(cursor):
    print("\n" + "="*50)
    print("BILAN FINAL DES TABLES OLIST DANS SQL SERVER :")
    print("="*50)
    sql = """
    SELECT t.name, SUM(p.rows) as nb_lignes
    FROM sys.tables t
    JOIN sys.partitions p ON t.object_id = p.object_id
    WHERE (t.name LIKE 'olist_%' OR t.name = 'product_category_name_translation')
      AND p.index_id IN (0,1)
    GROUP BY t.name
    ORDER BY t.name;
    """
    cursor.execute(sql)
    for row in cursor.fetchall():
        print(f"  - {row[0]:<35} : {row[1]:,} lignes")
    print("="*50)


def main():
    start = time.time()
    conn = pyodbc.connect(CONN_STR)
    conn.autocommit = False
    cursor = conn.cursor()

    create_schema(cursor)
    load_customers(cursor)
    load_orders(cursor)
    load_order_items(cursor)
    load_order_payments(cursor)
    load_order_reviews(cursor)
    load_products(cursor)
    load_sellers(cursor)
    load_translations(cursor)
    load_geolocation(cursor)

    print_summary(cursor)

    conn.close()
    elapsed = time.time() - start
    print(f"\nToutes les donnees Olist sont chargees en {elapsed:.1f} secondes ({elapsed/60:.2f} min) !")


if __name__ == "__main__":
    main()
