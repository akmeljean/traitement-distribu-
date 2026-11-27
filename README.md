# 🚀 Plateforme de Stockage Distribué & Analytique

Environnement Docker complet et prêt à l'emploi combinant :
- **Angular 18** (Interface utilisateur moderne & Dashboard)
- **Spring Boot 3** (Backend REST API & Orchestration JDBC / S3)
- **Trino** (Moteur SQL distribué pour requêtage fédéré cross-database)
- **PostgreSQL 16** (Base relationnelle Open-Source & Authentification)
- **Microsoft SQL Server 2022** (Base relationnelle d'entreprise)
- **Ceph Reef** (Stockage Distribué d'Objets S3, Blocs RBD & Fichiers CephFS)

---

## 🏛️ Architecture du Projet

```mermaid
flowchart TD
    User["Navigateur Utilisateur"] -->|Port 4200| Angular["Frontend Angular (Nginx)"]
    Angular -->|/api/ Proxy| SpringBoot["Backend Spring Boot (Port 8081)"]
    SpringBoot -->|JDBC Fédéré Port 8080| Trino["Trino Coordinator (Port 8080)"]
    SpringBoot -.->|Direct JDBC Port 5432| Postgres[("PostgreSQL 16\nPort 5432")]
    SpringBoot -.->|Direct JDBC Port 1433| SqlServer[("SQL Server 2022\nPort 1433")]
    SpringBoot -.->|API S3 Port 8000| Ceph[("Ceph Storage (Reef)\nPort 8000 / 6789")]
    
    Trino -->|Connecteur postgresql| Postgres
    Trino -->|Connecteur sqlserver| SqlServer
```

### Le rôle clé de Trino dans ce projet
Trino agit comme un **moteur de requêtes SQL distribué**. Il permet d'exécuter une **seule et même requête SQL** joignant des données résidant physiquement dans **PostgreSQL** et dans **SQL Server**, sans avoir besoin d'exporter ou de migrer les données :

```sql
SELECT 
    u.id AS user_id,
    u.name AS nom_client,
    u.country AS pays,
    o.order_id,
    o.product_name,
    o.amount,
    o.order_date
FROM postgres.public.users u
JOIN sqlserver.dbo.orders o ON u.id = o.user_id
ORDER BY o.amount DESC;
```

---

## 📦 Ports & Accès aux Services

| Service | Port Hôte | Description & Accès | Identifiants par défaut |
| :--- | :--- | :--- | :--- |
| **Angular Frontend** | `4200` | Interface Web : [http://localhost:4200](http://localhost:4200) | - |
| **Spring Boot API** | `8081` | API REST : [http://localhost:8081/api/status](http://localhost:8081/api/status) | - |
| **Trino Web UI** | `8080` | Console Web Trino : [http://localhost:8080](http://localhost:8080) | User: `admin` (sans mot de passe) |
| **Ceph S3 (RGW)** | `8000` | Passerelle S3 : [http://localhost:8000](http://localhost:8000) | Access: `cephadmin`, Secret: `cephpassword` |
| **Ceph Monitor (MON)**| `6789` | Port Moniteur Ceph | - |
| **PostgreSQL** | `5432` | Base `app_db` (Auth & Users) | User: `postgres`, Password: `postgres_password` |
| **SQL Server 2022**| `1433` | Base `app_db` (Orders) | User: `sa`, Password: `YourStrong@Passw0rd` |

---

## ⚡ Démarrage Rapide

### 1. Démarrer tous les conteneurs
Depuis la racine du projet (`c:\projet_stockage_distibuer`) :

```bash
docker compose up --build -d
```
*(ou `docker-compose up --build -d` selon votre version de Docker)*

### 2. Vérifier l'état des conteneurs
```bash
docker compose ps
```

### 3. Accéder à l'application
- Ouvrez votre navigateur sur **[http://localhost:4200](http://localhost:4200)**.
- Le dashboard affiche en temps réel l'état de santé des 5 services et vous permet d'exécuter les requêtes distribuées d'un simple clic !

---

## 🔍 Tester Trino en Ligne de Commande (CLI)

Vous pouvez vous connecter directement au shell interactif Trino dans le conteneur :

```bash
docker exec -it trino trino
```

Puis essayez les commandes suivantes :

```sql
-- 1. Lister les catalogues connectés (vous verrez postgres et sqlserver)
SHOW CATALOGS;

-- 2. Afficher les tables de PostgreSQL
SHOW TABLES FROM postgres.public;

-- 3. Afficher les tables de SQL Server
SHOW TABLES FROM sqlserver.dbo;

-- 4. Exécuter la jointure fédérée cross-database
SELECT u.name, u.country, o.product_name, o.amount 
FROM postgres.public.users u 
JOIN sqlserver.dbo.orders o ON u.id = o.user_id;
```

---

## 📦 Tester Ceph en Ligne de Commande

Vérifiez la santé et l'état de votre cluster Ceph en temps réel :

```bash
docker exec -it ceph ceph -s
```

Lister les pools Ceph :
```bash
docker exec -it ceph ceph df
```

Lister les utilisateurs RGW (S3) créés :
```bash
docker exec -it ceph radosgw-admin user list
```

---

## 📡 Endpoints de l'API Spring Boot

### Authentification PostgreSQL
- `POST /api/auth/login` : Vérifie l'email et le mot de passe dans la table `users` de PostgreSQL.
- `POST /api/auth/register` : Crée un nouvel utilisateur dans la table `users` de PostgreSQL.
- `GET /api/auth/demo-accounts` : Liste les comptes de test enregistrés dans PostgreSQL.

### Requêtes et Données
- `GET /api/status` : État de santé et connectivité des 5 services
- `GET /api/postgres/users` : Récupère les utilisateurs directement depuis PostgreSQL
- `GET /api/sqlserver/orders` : Récupère les commandes directement depuis SQL Server
- `GET /api/trino/catalogs` : Liste les catalogues Trino disponibles
- `GET /api/trino/cross-query` : Exécute la requête fédérée cross-database via Trino
- `POST /api/trino/query` : Exécute n'importe quelle requête SQL envoyée dans le body JSON :
  ```json
  {
    "query": "SELECT * FROM postgres.public.users"
  }
  ```

---

## 🛠️ Commandes Utiles de Maintenance

- **Voir les logs en direct :**
  ```bash
  docker compose logs -f
  ```
- **Voir les logs d'un service spécifique :**
  ```bash
  docker compose logs -f trino
  docker compose logs -f backend
  ```
- **Arrêter les conteneurs :**
  ```bash
  docker compose down
  ```
- **Arrêter et supprimer les volumes (remise à zéro des données) :**
  ```bash
  docker compose down -v
  ```
