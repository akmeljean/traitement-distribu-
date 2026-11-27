import pyodbc
conn = pyodbc.connect("DRIVER={SQL Server};SERVER=localhost,1433;DATABASE=app_db;UID=sa;PWD=YourStrong@Passw0rd;")
cur = conn.cursor()
cur.execute("SELECT name, create_date FROM sys.tables WHERE name LIKE 'hm_%' ORDER BY create_date")
rows = cur.fetchall()
if rows:
    print("Tables trouvees:")
    for r in rows:
        print(" ", r)
    for t in ["hm_articles", "hm_customers", "hm_transactions"]:
        try:
            cur.execute(f"SELECT COUNT(*) FROM dbo.{t}")
            print(f"  {t}: {cur.fetchone()[0]:,} lignes")
        except Exception as e:
            print(f"  {t}: {e}")
else:
    print("Aucune table hm_ trouvee pour linstant - chargement pas encore commence")
conn.close()
