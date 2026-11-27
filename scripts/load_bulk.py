"""
Chargement H&M robuste via sqlcmd Docker.
Utilise BULK INSERT via fichiers SQL temporaires dans le conteneur.
Stratégie : copier les CSV dans le conteneur, puis BULK INSERT.
"""
import subprocess
import os
import time

DATA_DIR = r"c:\projet_stockage_distibuer\data\h_and_m"


def sqlcmd(sql, timeout=300):
    """Execute une commande T-SQL via sqlcmd dans le conteneur."""
    result = subprocess.run(
        ["docker", "exec", "sqlserver",
         "/opt/mssql-tools18/bin/sqlcmd",
         "-S", "localhost", "-U", "sa", "-P", "YourStrong@Passw0rd",
         "-C", "-Q", sql],
        capture_output=True, text=True, timeout=timeout
    )
    return result.returncode, result.stdout, result.stderr


def wait_for_sqlserver(max_wait=120):
    print("Attente SQL Server...")
    for i in range(max_wait // 5):
        rc, out, err = sqlcmd("SELECT 1")
        if rc == 0:
            print(f"  SQL Server pret ({i*5}s)")
            return True
        time.sleep(5)
    return False


def create_tables():
    print("\nCreation des tables H&M...")
    sql = """
    IF OBJECT_ID('dbo.hm_articles','U') IS NOT NULL DROP TABLE dbo.hm_articles;
    CREATE TABLE dbo.hm_articles (
        article_id BIGINT PRIMARY KEY,
        product_code BIGINT, prod_name NVARCHAR(500),
        product_type_no INT, product_type_name NVARCHAR(200),
        product_group_name NVARCHAR(200),
        graphical_appearance_no BIGINT, graphical_appearance_name NVARCHAR(200),
        colour_group_code INT, colour_group_name NVARCHAR(200),
        perceived_colour_value_id INT, perceived_colour_value_name NVARCHAR(200),
        perceived_colour_master_id INT, perceived_colour_master_name NVARCHAR(200),
        department_no INT, department_name NVARCHAR(200),
        index_code NVARCHAR(10), index_name NVARCHAR(200),
        index_group_no INT, index_group_name NVARCHAR(200),
        section_no INT, section_name NVARCHAR(200),
        garment_group_no INT, garment_group_name NVARCHAR(200),
        detail_desc NVARCHAR(MAX)
    );
    IF OBJECT_ID('dbo.hm_customers','U') IS NOT NULL DROP TABLE dbo.hm_customers;
    CREATE TABLE dbo.hm_customers (
        customer_id NVARCHAR(100) PRIMARY KEY,
        FN FLOAT, Active FLOAT,
        club_member_status NVARCHAR(50),
        fashion_news_frequency NVARCHAR(50),
        age FLOAT, postal_code NVARCHAR(100)
    );
    IF OBJECT_ID('dbo.hm_transactions','U') IS NOT NULL DROP TABLE dbo.hm_transactions;
    CREATE TABLE dbo.hm_transactions (
        id BIGINT IDENTITY(1,1) PRIMARY KEY,
        t_dat DATE, customer_id NVARCHAR(100),
        article_id BIGINT, price FLOAT, sales_channel_id INT
    );
    CREATE INDEX IX_trans_cust ON dbo.hm_transactions(customer_id);
    CREATE INDEX IX_trans_art  ON dbo.hm_transactions(article_id);
    """
    rc, out, err = sqlcmd(sql, timeout=60)
    if rc != 0:
        print(f"  ERREUR: {err}")
    else:
        print("  Tables creees OK")


def copy_csv_to_container(local_path, container_path):
    """Copie un CSV local dans le conteneur."""
    result = subprocess.run(
        ["docker", "cp", local_path, f"sqlserver:{container_path}"],
        capture_output=True, text=True, timeout=600
    )
    return result.returncode == 0


def bulk_insert(table, container_csv, format_file_content, field_terminator="','", row_terminator=r"'\n'"):
    """Lance un BULK INSERT depuis le conteneur."""
    sql = f"""
    BULK INSERT dbo.{table}
    FROM '{container_csv}'
    WITH (
        FIRSTROW = 2,
        FIELDTERMINATOR = ',',
        ROWTERMINATOR = '\\n',
        TABLOCK,
        CODEPAGE = '65001',
        MAXERRORS = 1000
    );
    """
    rc, out, err = sqlcmd(sql, timeout=7200)
    return rc, out, err


def count_rows(table):
    rc, out, err = sqlcmd(f"SELECT COUNT(*) FROM dbo.{table}")
    if rc == 0:
        lines = [l.strip() for l in out.strip().split('\n') if l.strip() and not l.strip().startswith('-')]
        for line in lines:
            try:
                return int(line)
            except:
                pass
    return -1


if __name__ == "__main__":
    start = time.time()

    if not wait_for_sqlserver():
        print("SQL Server inaccessible, abandon.")
        exit(1)

    create_tables()

    # Copie et chargement articles
    print("\nCopie articles.csv vers conteneur...")
    if copy_csv_to_container(
        os.path.join(DATA_DIR, "articles.csv"),
        "/tmp/articles.csv"
    ):
        print("  Copie OK. BULK INSERT articles...")
        rc, out, err = bulk_insert("hm_articles", "/tmp/articles.csv", None)
        n = count_rows("hm_articles")
        print(f"  hm_articles: {n:,} lignes" if n >= 0 else f"  Erreur: {err[:200]}")
    else:
        print("  Echec copie articles.csv")

    # Copie et chargement customers
    print("\nCopie customers.csv vers conteneur...")
    if copy_csv_to_container(
        os.path.join(DATA_DIR, "customers.csv"),
        "/tmp/customers.csv"
    ):
        print("  Copie OK. BULK INSERT customers...")
        rc, out, err = bulk_insert("hm_customers", "/tmp/customers.csv", None)
        n = count_rows("hm_customers")
        print(f"  hm_customers: {n:,} lignes" if n >= 0 else f"  Erreur: {err[:200]}")
    else:
        print("  Echec copie customers.csv")

    # Copie et chargement transactions
    print("\nCopie transactions_train.csv vers conteneur (3.3 GB, patience)...")
    if copy_csv_to_container(
        os.path.join(DATA_DIR, "transactions_train.csv"),
        "/tmp/transactions.csv"
    ):
        print("  Copie OK. BULK INSERT transactions (peut prendre 30-60 min)...")
        rc, out, err = bulk_insert("hm_transactions", "/tmp/transactions.csv", None)
        n = count_rows("hm_transactions")
        print(f"  hm_transactions: {n:,} lignes" if n >= 0 else f"  Erreur: {err[:200]}")
    else:
        print("  Echec copie transactions.csv")

    # Résumé
    elapsed = time.time() - start
    print(f"\n=== RESUME FINAL ===")
    for t in ["hm_articles", "hm_customers", "hm_transactions"]:
        n = count_rows(t)
        print(f"  {t}: {n:,} lignes")
    print(f"Termine en {elapsed/60:.1f} minutes")
