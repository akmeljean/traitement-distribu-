# 📘 Documentation Technique Complète — Data Platform (Lakehouse & Stockage Distribué)

> **Document de Référence Technique & Architecture Système**  
> **Auteur :** Lead Architect & Senior Technical Writer  
> **Date de dernière mise à jour :** 26 Novembre 2026  
> **Statut du projet :** Prêt pour la Pré-production / Validation Entreprise  
> **Version de la plateforme :** 2.4.0-RELEASE

---

## 📑 Table des Matières

1. [Présentation générale du projet](#1-présentation-générale-du-projet)
2. [Besoins et exigences](#2-besoins-et-exigences)
3. [Environnement technique](#3-environnement-technique)
4. [Architecture globale du projet](#4-architecture-globale-du-projet)
5. [Structure détaillée du projet](#5-structure-détaillée-du-projet)
6. [Fonctionnalités du projet](#6-fonctionnalités-du-projet)
7. [Authentification et sécurité](#7-authentification-et-sécurité)
8. [Base de données et gestion des données](#8-base-de-données-et-gestion-des-données)
9. [Historique du développement et modifications effectuées](#9-historique-du-développement-et-modifications-effectuées)
10. [API et communication](#10-api-et-communication)
11. [Tests et qualité du code](#11-tests-et-qualité-du-code)
12. [Déploiement et configuration](#12-déploiement-et-configuration)
13. [Difficultés rencontrées et solutions apportées](#13-difficultés-rencontrées-et-solutions-apportées)
14. [État actuel du projet](#14-état-actuel-du-projet)
15. [Perspectives et améliorations futures](#15-perspectives-et-améliorations-futures)
16. [Conclusion](#16-conclusion)

---

## 1. Présentation générale du projet

### 1.1 Nom du projet
**Data Platform — Distributed Storage, Modern Lakehouse & Federated Analytics Platform**

### 1.2 Contexte
Dans les organisations modernes, les données opérationnelles sont éclatées entre des systèmes relationnels transactionnels (OLTP) hétérogènes (PostgreSQL, Microsoft SQL Server, MariaDB), des entrepôts de données historiques et des clusters de stockage non structuré. Les équipes de Data Engineering et d'analytique sont fréquemment confrontées au cloisonnement des données (*data silos*), à des temps de latence élevés pour déplacer les tables vers un Data Warehouse centralisé et à des coûts d'infrastructure exorbitants liés aux solutions propriétaires en cloud public.

### 1.3 Présentation générale
**Data Platform** est une infrastructure unifiée et conteneurisée de type **Modern Data Lakehouse**. Elle combine la robustesse du stockage distribué d'objets sur site via **Ceph (Reef)** compatible Amazon S3, la puissance d'un moteur SQL massivement parallèle distribué (**Trino 444**), la gestion de tables transactionnelles modernes (**Apache Iceberg**), une couche d'ingestion streaming en mémoire (**PyArrow / Parquet**) et une interface de pilotage web réactive conçue en **Angular 18**, orchestrée par une API REST sécurisée en **Spring Boot 3**.

### 1.4 Problématique
Comment permettre à une organisation de :
1. **Fédérer et requêter instantanément** des sources hétérogènes (PostgreSQL, SQL Server, MariaDB, Ceph S3) sans ETL lourd préalable ?
2. **Extraire et compacter** des flux transactionnels volumineux vers un stockage objet économique sous forme de fichiers colonnaires Apache Parquet optimisés ?
3. **Garantir l'intégrité et la résilience** des opérations concurrentes d'ingestion sans collision d'écriture tout en sécurisant rigoureusement les accès aux données d'entreprise ?

### 1.5 Objectifs principaux
- **Fédération de requêtes SQL cross-database** : Exécuter une requête unique joignant en temps réel des tables résidant physiquement dans PostgreSQL, SQL Server et MariaDB.
- **Stockage d'objets distribué et souverain** : Déployer et piloter un cluster Ceph autonome exposant une passerelle S3 (RADOS Gateway) pour stocker les formats colonnaires.
- **Architecture Lakehouse moderne** : Supporter le format Apache Iceberg afin de bénéficier de transactions ACID, d'évolution de schéma et de compaction de fichiers (*small files mitigation*).
- **Sécurité et Gouvernance d'Entreprise** : Mettre en œuvre une authentification robuste à double jeton (JWT Access Token 15 min + Refresh Token 30 min) couplée à un cache mémoire Redis pour la révocation instantanée et les verrous distribués anti-conflits.
- **Expérience utilisateur épurée et professionnelle** : Offrir une interface utilisateur SaaS (inspirée de Linear, Vercel et Supabase) dédiée aux ingénieurs données.

### 1.6 Public cible
- **Data Engineers** : Configuration de sources, suivi des pipelines d'extraction, optimisation de compactage Iceberg et gestion du cycle de vie des données.
- **Data Analysts / Scientists** : Exploration instantanée de métadonnées, requêtage ad-hoc fédéré sans configuration de connecteurs locaux complexes.
- **Administrateurs Système & DevOps** : Surveillance de l'état de santé des nœuds distribués, sauvegarde automatisée et reprise après sinistre (DRP).

### 1.7 Périmètre fonctionnel
Le projet couvre le cycle complet de la donnée :
- Connexion et catalogage dynamique de bases distantes.
- Profiling de schéma et prévisualisation d'échantillons en lecture seule.
- Extraction streaming par lots avec sérialisation PyArrow et compression Snappy.
- Dépôt dans le bucket Ceph S3 et enregistrement dans le Metastore Trino.
- Console SQL interactive avec colorisation, historique et export.
- Sécurisation de l'API avec isolation des privilèges et verrous d'ingestion.

---

## 2. Besoins et exigences

### 2.1 Besoins fonctionnels
- **Gestion des sources de données (Data Sources CRUD)** : Permettre l'enregistrement, la modification, la déconnexion et la suppression de sources (PostgreSQL, SQL Server, MariaDB, Iceberg).
- **Test de connectivité pas à pas** : Diagnostiquer les échecs de connexion à travers 4 étapes séquentielles : résolution DNS de l'hôte, poignée de main TCP sur le port, authentification des identifiants et sélection du catalogue/base.
- **Explorateur d'entrepôt (Source Explorer)** : Navigation dynamique `SGBD -> Base de données -> Schéma -> Tables` avec affichage des types de colonnes, des clés primaires et de la nullabilité.
- **Ingestion & Extraction ETL continue** : Extraction progressive par lots (batch streaming) depuis les bases opérationnelles vers des fichiers Apache Parquet compressés avec Snappy dans Ceph S3.
- **Optimisation des tables (Table Compaction)** : Exécution de commandes de réorganisation et de fusion de petits fichiers Parquet pour Apache Iceberg.
- **Sauvegarde et Restauration (Disaster Recovery)** : Automatisation des sauvegardes complètes de la base système (`app_db`) compressées et déportées vers le stockage objet Ceph.

### 2.2 Besoins non fonctionnels
- **Haute disponibilité et reprise sur panne** : Persistance intégrale des configurations et métadonnées en base relationnelle avec redémarrage sans perte d'état (`restart: unless-stopped`).
- **Idempotence des pipelines** : Toute extraction déclenchée doit pouvoir être rejouée ou écrasée sans incohérence des index.
- **Conformité des temps de réponse** : L'accès aux métadonnées des tables et la vérification de santé des clusters doivent s'exécuter en moins de 500 ms grâce à un pool de connexions HikariCP optimisé.

### 2.3 Contraintes techniques
- **Environnement conteneurisé** : Tous les services doivent s'exécuter de manière cohérente au sein d'un réseau pont Docker (`app-network`).
- **Support cross-platform** : Compatibilité garantie aussi bien sous les environnements hôtes Windows (via Docker Desktop / WSL2) que Linux natif.
- **Gestion stricte des ressources** : Prévention des saturations mémoire (`OutOfMemoryError`) lors de l'extraction de tables contenant des millions de lignes grâce à un streaming de curseur serveur.

### 2.4 Exigences de sécurité
- **Stateless Authentication** : Aucune session utilisateur stockée en mémoire applicative Java ; chaque requête HTTP API doit être signée par un jeton JWT valide (HMAC-SHA512).
- **Révocation et rotation des sessions** : Les Refresh Tokens doivent avoir une durée de vie stricte de 30 minutes, être révoqués immédiatement lors de la déconnexion et invalidés dans Redis.
- **Verrouillage distribué (Anti-collision)** : Deux jobs d'ingestion simultanés ne doivent jamais pouvoir écrire en même temps sur la même table de destination afin de proscrire la corruption de métadonnées.
- **Protection des accès non authentifiés** : Tout endpoint sensible `/api/**` (hors authentification publique et vérification de santé) doit rejeter les requêtes non signées avec un code `HTTP 403 Forbidden`.

### 2.5 Exigences de performance et de scalabilité
- **Lecture colonnaire optimisée** : Utilisation exclusive du format Parquet avec compression Snappy pour minimiser les entrées/sorties disque et la bande passante réseau.
- **Poussée des prédicats (Predicate Pushdown)** : Délégation de l'exécution des filtres `WHERE` directement aux moteurs sources (PostgreSQL, SQL Server) via les connecteurs Trino pour réduire les volumes transférés.

---

## 3. Environnement technique

| Catégorie | Technologie / Outil | Version | Rôle précis dans le projet | Justification du choix |
| :--- | :--- | :--- | :--- | :--- |
| **Frontend UI** | **Angular** | `18.2.x` | Interface utilisateur SPA réactive | Composants autonomes (*Standalone Components*), signaux et typage strict TypeScript. |
| **Serveur Web Frontend**| **Nginx** | `Alpine` | Serveur web statique & Reverse Proxy | Serveur ultra-léger servant l'application Angular compilée et routant `/api/` vers le backend. |
| **Backend API** | **Spring Boot** | `3.3.5` | Cœur applicatif REST, sécurité et orchestration | Framework Java d'entreprise, écosystème mature, intégration JDBC native et Spring Security 6. |
| **Moteur Runtime** | **Eclipse Temurin JDK**| `21 (LTS)` | Machine Virtuelle Java (JVM) | Version LTS moderne supportant les threads virtuels et les performances optimisées. |
| **Moteur Analytique** | **Trino (ex-PrestoSQL)**| `444` | Moteur SQL distribué massivement parallèle | Permet l'exécution de requêtes fédérées cross-database joignant Postgres, SQL Server et Ceph. |
| **Stockage d'Objets** | **Ceph (Reef)** | `latest-reef`| Cluster de stockage distribué S3 / RADOS | Solution open-source de stockage objet sur site éliminant la dépendance aux clouds propriétaires. |
| **Table Format** | **Apache Iceberg** | `1.5.0` | Format de table ouvert pour Lakehouse | Transactions ACID, évolution de schéma et partitionnement masqué sur stockage S3. |
| **Cache & Verrous** | **Redis** | `7-alpine` | Stockage clé-valeur en mémoire | Gestion du cycle de vie des Refresh Tokens (TTL 30 min), blacklistage et verrous d'ingestion. |
| **Base Relationnelle**| **PostgreSQL** | `16-alpine` | Base de métadonnées système et utilisateurs | RDBMS fiable pour stocker les comptes, les configurations de sources persistées et l'audit. |
| **Base Entreprise** | **Microsoft SQL Server**| `2022-latest`| Source de données relationnelle OLTP d'entreprise | Simulation des systèmes ERP transactionnels historiques d'entreprise. |
| **Base Open-Source** | **MariaDB** | `11` | Source de données relationnelle pour inventaires | Source transactionnelle pour simuler des flux d'approvisionnement et stocks. |
| **ETL & Sérialisation**| **PyArrow / Python** | `3.11 / 15.0+`| Extraction, conversion colonnaire et transport | Traitement vectorisé en mémoire C++ haute vitesse sans surcharge Garbage Collector. |
| **Connectivité S3** | **Boto3** | `1.34+` | Client SDK Python pour Ceph S3 Gateway | Interaction native avec l'API compatible Amazon S3 exposée par Ceph RGW. |
| **Pilotes JDBC** | HikariCP, Trino JDBC, PG JDBC, MSSQL JDBC | Divers | Pools de connexions et exécution SQL | Gestion résiliente et réutilisable des sockets réseau vers les bases de données. |
| **Conteneurisation** | **Docker & Docker Compose**| `v2.x` | Déploiement et orchestration locale | Reproductibilité stricte de l'environnement complet en une seule commande. |

---

## 4. Architecture globale du projet

### 4.1 Présentation de l'architecture
L'architecture adopte un modèle en couches distribuées découplant l'affichage utilisateur, la logique de commande, l'orchestration de requêtes et le stockage sous-jacent.

```mermaid
flowchart TD
    %% ==========================================
    %% 1. PLAN PRÉSENTATION & CLIENT
    %% ==========================================
    subgraph ClientPlane ["1. Plan Présentation & Accès Client"]
        Browser["Navigateur Client\n(Angular 18 SPA)"]
        Nginx["Serveur Web & Reverse Proxy Nginx\n(Conteneur: frontend | Port: 4200)"]
    end

    %% ==========================================
    %% 2. PLAN APPLICATIF & SÉCURITÉ
    %% ==========================================
    subgraph AppPlane ["2. Plan Applicatif, Sécurité & Ingestion"]
        Backend["Backend REST API Spring Boot 3\n(Conteneur: backend | Port: 8081)\n• Filtre Stateless JWT\n• Pool de connexions HikariCP\n• Service d'orchestration QueryService"]
        RedisNode[("Cache & Verrous Redis 7\n(Conteneur: redis | Port: 6379)\n• Refresh Tokens (TTL 30 min)\n• Blacklist Jetons révoqués\n• Verrous distribués anti-collision")]
        IngestService["Service d'Ingestion ETL Python\n(Conteneur: ingestion-service | Port: 5005)\n• Batching mémoire PyArrow\n• Compression colonnaire Snappy\n• Client S3 Boto3"]
    end

    %% ==========================================
    %% 3. PLAN MOTEUR ANALYTIQUE DISTRIBUÉ
    %% ==========================================
    subgraph EnginePlane ["3. Plan Moteur SQL & Lakehouse"]
        TrinoCluster["Coordinateur Trino 444\n(Conteneur: trino | Port: 8080)\n• Moteur SQL massivement parallèle\n• Jointures fédérées cross-database\n• Optimiseur de requêtes distribuées"]
        IcebergRest["Catalogue Apache Iceberg REST\n(Conteneur: iceberg-rest | Port: 8181)\n• Métadonnées de tables ACID\n• Compaction & Time Travel"]
    end

    %% ==========================================
    %% 4. PLAN STOCKAGE & BASES DE DONNÉES
    %% ==========================================
    subgraph StoragePlane ["4. Plan Stockage Physique & Bases de Données"]
        PostgresDB[("PostgreSQL 16\n(Conteneur: postgres | Port: 5432)\n• Base app_db\n• Table users (Auth)\n• Table data_sources (Persistée)")]
        SqlServerDB[("Microsoft SQL Server 2022\n(Conteneur: sqlserver | Port: 1433)\n• Base app_db\n• Table transactionnelle orders")]
        MariaDBNode[("MariaDB 11\n(Conteneur: mariadb | Port: 3306)\n• Base app_db\n• Tables products & inventory")]
        CephStorage[("Cluster Stockage Ceph Reef\n(Conteneur: ceph | Ports: 8000 S3 / 6789 MON)\n• RADOS Gateway (Passerelle S3)\n• Bucket: storage-bucket\n• Fichiers Parquet & Backups DRP")]
    end

    %% ==========================================
    %% FLUX ET INTERACTIONS RÉSEAU
    %% ==========================================
    Browser -->|HTTP / JSON (Port 4200)| Nginx
    Nginx -->|Proxy /api/ vers Backend| Backend

    Backend <-->|RESP Protocol (Port 6379)\nTokens & Verrous| RedisNode
    Backend -->|Ordre d'extraction /extract| IngestService
    Backend -->|JDBC Port 8080\nRequêtes Fédérées| TrinoCluster
    Backend -->|Maintenance Compaction| TrinoCluster

    Backend -.->|Direct JDBC 5432| PostgresDB
    Backend -.->|Direct JDBC 1433| SqlServerDB
    Backend -.->|Direct JDBC 3306| MariaDBNode

    IngestService -->|Extraction Batch (ODBC 1433)| SqlServerDB
    IngestService -->|Upload Parquet Snappy (S3 API 8000)| CephStorage

    TrinoCluster -->|Connecteur JDBC postgresql| PostgresDB
    TrinoCluster -->|Connecteur JDBC sqlserver| SqlServerDB
    TrinoCluster -->|Connecteur JDBC mariadb| MariaDBNode
    TrinoCluster -->|Connecteur Iceberg REST| IcebergRest
    TrinoCluster -->|Lectures directes S3 Parquet| CephStorage
    IcebergRest -->|Métadonnées Tables S3| CephStorage

    PostgresDB -.->|Dump gzip planifié (DRP)| CephStorage
```

#### 🏛️ Schéma d'Architecture Globale du Système (Représentation Détaillée & Universelle)

```text
========================================================================================================
                                1. PLAN PRÉSENTATION & ACCÈS CLIENT
========================================================================================================
  [ Navigateur Utilisateur ]  (Chrome / Edge / Firefox - Angular 18 Single Page Application)
             │
             │ HTTP / JSON (Port 4200)
             ▼
  ┌────────────────────────────────────────────────────────────────────────────────────────────────────┐
  │                           SERVEUR WEB & REVERSE PROXY NGINX (Port 4200)                            │
  │   - Distribution des assets compilés Angular 18 (HTML / JS / CSS)                                 │
  │   - Proxy transparent des requêtes API : /api/* ──> Backend Spring Boot (Port 8081)               │
  └──────────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                     │
                                                     │ HTTP / REST + Header Authorization: Bearer <JWT>
                                                     ▼
========================================================================================================
                          2. PLAN APPLICATIF, SÉCURITÉ & INGESTION (SPRING BOOT / REDIS)
========================================================================================================
  ┌──────────────────────────────────────────────────┬─────────────────────────────────────────────────┐
  │         BACKEND SPRING BOOT 3 (Port 8081)        │            REDIS 7 CACHE & LOCK (Port 6379)     │
  │  • Spring Security 6 (Stateless JWT Filter)      │   <──RESP──>  • Refresh Tokens (TTL 30 min)     │
  │  • Access Token (15 min) / Refresh (30 min)      │   Protocol    • Blacklist Jetons Révoqués       │
  │  • Pool de Connexions HikariCP Multi-SGBD        │               • Verrous Ingestion (lock:ingest) │
  │  • Contrôleur de Compaction Iceberg Trigger      │                                                 │
  └──────────────────────────┬───────────────────────┴─────────────────────────────────────────────────┘
                             │
            ┌────────────────┼────────────────────────────────────────┐
            │                │                                        │
            │ Ordre /extract │ Requêtes Fédérées                      │ Découverte Métadonnées
            │ HTTP POST      │ JDBC (Port 8080)                       │ JDBC Direct
            ▼                ▼                                        ▼
  ┌───────────────────┐    ┌───────────────────────────────────┐    ┌──────────────────────────────────┐
  │ SERVICE INGESTION │    │    3. MOTEUR ANALYTIQUE TRINO     │    │   4. BASES DE DONNÉES OLTP       │
  │  PYTHON (5005)    │    │        COORDINATOR (8080)         │    │                                  │
  │ • PyArrow Batch   │    │  • Moteur SQL Massif Distribué    │    │ • PostgreSQL 16 (Port 5432)      │
  │ • Snappy Parquet  │    │  • Connecteurs JDBC Fédérés       │    │   - Users & Auth                 │
  │ • Client Boto3 S3 │    │  • Requêtes Cross-SGBD instantanées│   │   - Table data_sources (Persistée)│
  └─────────┬─────────┘    └─────────────────┬─────────────────┘    │ • SQL Server 2022 (Port 1433)    │
            │                                │                      │   - Base app_db (Table orders)   │
            │ Upload Parquet                 │ Jointure Fédérée     │ • MariaDB 11 (Port 3306)         │
            │ S3 API                         │ & Lectures           │   - Tables products & inventory  │
            ▼                                ▼                      └──────────────────────────────────┘
========================================================================================================
                          5. PLAN STOCKAGE DISTRIBUÉ & LAKEHOUSE (CEPH S3 / ICEBERG)
========================================================================================================
  ┌────────────────────────────────────────────────────────────────────────────────────────────────────┐
  │                       CLUSTER CEPH REEF (Passerelle RADOS S3 - Port 8000)                          │
  │                                                                                                    │
  │   📦 BUCKET : storage-bucket                                                                       │
  │   ├── /datalake/                                                                                   │
  │   │     └── [Fichiers colonnaires Apache Parquet compressés en Snappy]                            │
  │   ├── /iceberg/                                                                                    │
  │   │     └── [Entrepôt de tables transactionnelles ACID via Apache Iceberg REST Catalog : 8181]     │
  │   └── /backups/postgres/                                                                           │
  │         └── [Dumps compressés gzip Disaster Recovery avec rétention sur 7 jours]                   │
  └────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Architecture Frontend
Le frontend est développé avec le framework **Angular 18** en mode composant autonome (*Standalone Component Architecture*). Il comprend :
- `AppComponent` : Composant racine gérant l'état global de navigation, la modale d'authentification, les onglets fonctionnels et les fenêtres tiroirs (*drawers*).
- `authInterceptor` : Intercepteur HTTP fonctionnel Angular inspectant chaque requête sortante, injectant le token `Authorization: Bearer <token>`, interceptant les codes d'erreur `401 Unauthorized` pour négocier automatiquement un nouveau jeton via le Refresh Token sans déconnecter l'utilisateur.

### 4.3 Architecture Backend
Le backend repose sur **Spring Boot 3.3.5** structuré selon les standards d'architecture en couches :
- **Couche Sécurité (`com.example.demo.security`)** : Filtre d'interception de requêtes `JwtAuthenticationFilter`, fournisseur de hachage `PasswordEncoder` (BCrypt), et service de signature/validation `JwtService`.
- **Couche Contrôleurs (`com.example.demo.controller`)** : Exposition des endpoints RESTful sous le préfixe unifié `/api`.
- **Couche Services Métier (`com.example.demo.service`)** :
  - `AuthService` : Gestion du cycle de vie des utilisateurs, vérification des identifiants et révocation.
  - `RedisAuthService` : Interaction atomique avec le serveur Redis pour la conservation des tokens et l'acquisition de verrous d'ingestion.
  - `QueryService` : Gestionnaire de pools de connexions JDBC HikariCP multi-bases, exécution des requêtes distribuées et découverte de schémas.

### 4.4 Parcours d'une requête utilisateur authentifiée
Le diagramme suivant détaille la cinématique complète lors de la consultation des tables distantes :

```mermaid
sequenceDiagram
    autonumber
    actor User as Ingénieur Data
    participant Front as Frontend (Angular)
    participant Back as Backend (Spring Boot)
    participant Sec as JwtFilter & Redis
    participant Trino as Moteur Trino
    participant DB as Bases Distantes (Postgres / SQL Server)

    User->>Front: Clique sur "Source Explorer" (ex: SQL Server)
    Front->>Back: GET /api/explorer/sqlserver/databases/app_db/tables
    Note over Front,Back: Header: Authorization: Bearer <Access_Token>
    Back->>Sec: Validation du jeton JWT & Vérification Blacklist Redis
    Sec-->>Back: Jeton valide (Non révoqué)
    Back->>DB: Interrogation métadonnées via Pool JDBC (HikariCP)
    DB-->>Back: Liste des tables, types et volumes
    Back-->>Front: Réponse JSON (HTTP 200 OK)
    Front-->>User: Affichage interactif des tables et des schémas
```

### 4.5 Parcours de l'authentification et du renouvellement de jeton
Le cycle d'authentification garantit une session continue avec expiration rapide du jeton d'accès :

```mermaid
sequenceDiagram
    autonumber
    actor User as Utilisateur
    participant Front as Angular (authInterceptor)
    participant Back as AuthService (Spring Boot)
    participant Redis as Redis (auth:refresh:<id>)

    User->>Front: Saisit email et mot de passe
    Front->>Back: POST /api/auth/login
    Back->>Back: Vérification BCrypt du mot de passe
    Back->>Back: Génération Access Token (15m) & Refresh Token (30m)
    Back->>Redis: SET auth:refresh:<userId> = <token> (TTL 1800s)
    Back-->>Front: Retourne accessToken + refreshToken
    Front->>Front: Stocke en LocalStorage

    Note over Front,Back: 15 minutes plus tard...
    Front->>Back: GET /api/explorer/sources (Token expiré)
    Back-->>Front: HTTP 401 Unauthorized
    Front->>Back: POST /api/auth/refresh { refreshToken }
    Back->>Redis: Vérifie correspondance et validité du Refresh Token
    Redis-->>Back: Token valide
    Back->>Back: Génère nouvel Access Token + nouveau Refresh Token
    Back->>Redis: Rotation du token dans Redis (TTL 1800s)
    Back-->>Front: Retourne nouveaux jetons
    Front->>Back: Rejoue automatiquement la requête d'origine
    Back-->>Front: HTTP 200 OK
```

---

## 5. Structure détaillée du projet

L'arborescence des fichiers significatifs est documentée ci-dessous :

```
c:\projet_stockage_distibuer\
├── .env                              # Variables d'environnement globales du cluster
├── .gitignore                        # Exclusions Git (fichiers temporaires, builds)
├── docker-compose.yml                # Définition multi-conteneurs de l'infrastructure
├── README.md                         # Guide d'accueil synthétique du projet
├── PROJECT_DOCUMENTATION.md          # Documentation technique exhaustive (ce document)
│
├── init-scripts/                     # Scripts SQL d'initialisation des bases au premier lancement
│   ├── postgres/
│   │   └── 01-init.sql               # Création table users et injection des comptes de test
│   ├── sqlserver/
│   │   └── 01-init.sql               # Création base app_db, table orders et données d'exemple
│   └── mariadb/
│       ├── 01-init.sql               # Création tables mariadb_products, inventory, suppliers
│       └── 02-seed-millions.sql      # Procédures pour générer des volumes de test massifs
│
├── trino/                            # Configuration du coordinateur Trino
│   └── etc/
│       └── catalog/
│           ├── postgres.properties   # Connecteur Trino vers PostgreSQL
│           ├── sqlserver.properties  # Connecteur Trino vers Microsoft SQL Server
│           ├── mariadb.properties    # Connecteur Trino vers MariaDB
│           ├── ceph.properties       # Connecteur Hive Metastore pointant vers Ceph S3
│           └── iceberg.properties    # Connecteur Iceberg JDBC/S3 pointant vers Ceph S3
│
├── backend/                          # Microservice Spring Boot 3
│   ├── Dockerfile                    # Construction multi-stage Maven 3.9 + JRE 21
│   ├── pom.xml                       # Dépendances Maven (Spring Security, Redis, JWT, JDBC)
│   └── src/
│       └── main/
│           ├── resources/
│           │   └── application.yml   # Propriétés de configuration Spring (Ports, JWT, JDBC)
│           └── java/com/example/demo/
│               ├── DemoApplication.java          # Point d'entrée Spring Boot
│               ├── config/
│               │   └── SecurityConfig.java       # Configuration Spring Security 6 (Stateless, CORS)
│               ├── security/
│               │   ├── JwtService.java           # Signature, décodage et validation des jetons JWT
│               │   └── JwtAuthenticationFilter.java # Filtre HTTP validant le header Authorization
│               ├── service/
│               │   ├── AuthService.java          # Logique d'authentification et hachage
│               │   ├── RedisAuthService.java     # Gestion Redis : refresh, blacklist, verrous
│               │   └── QueryService.java         # Exécution requêtes, pools HikariCP, compaction
│               └── controller/
│                   ├── AuthController.java       # Endpoints /api/auth/* (login, refresh, logout)
│                   ├── DataController.java       # Endpoints /api/status, requêtes directes et Iceberg
│                   ├── ExplorerController.java   # Endpoints /api/explorer/* (sources, métadonnées)
│                   ├── IngestionController.java  # Proxy /api/ingestion/* avec verrous distribués
│                   └── GlobalExceptionHandler.java # Formatage d'erreurs HTTP uniforme en JSON
│
├── frontend/                         # Application Web Single Page Angular 18
│   ├── Dockerfile                    # Construction multi-stage Node 20 + Nginx Alpine
│   ├── nginx.conf                    # Configuration Nginx (Routage Angular & Proxy API)
│   ├── package.json                  # Dépendances NPM (Angular, Lucide, RxJS)
│   └── src/
│       ├── index.html                # Point d'entrée HTML
│       ├── main.ts                   # Bootstrapping de l'application Angular
│       ├── styles.css                # Styles globaux et variables de thème
│       └── app/
│           ├── app.config.ts         # Configuration des providers HTTP et intercepteurs
│           ├── auth.interceptor.ts   # Intercepteur HTTP injectant le JWT et gérant le refresh
│           ├── app.component.html    # Gabarit principal (Login, Dashboard, Data Sources, Console)
│           ├── app.component.ts      # Contrôleur TypeScript (Navigation, logique d'état, formulaires)
│           └── app.component.css     # Règles CSS professionnelles (Alignements, cartes, animations)
│
├── scripts/                          # Moteur d'ingestion ETL et utilitaires Disaster Recovery
│   ├── Dockerfile                    # Conteneurisation du service d'ingestion (Python 3.11 + ODBC)
│   ├── requirements.txt              # Bibliothèques Python (pyodbc, pyarrow, boto3)
│   ├── ingest_service.py             # Cœur du pipeline ETL (Extraction batch, streaming, Snappy S3)
│   ├── ingest_api_server.py          # Serveur HTTP exposant l'API d'ingestion sur le port 5005
│   └── backup_metastore.py           # Script Disaster Recovery sauvegardant PostgreSQL sur Ceph S3
│
└── data/                             # Volume partagé pour les sauvegardes et données temporaires
```

---

## 6. Fonctionnalités du projet

### 6.1 Tableau récapitulatif des fonctionnalités

| Fonctionnalité | Composants impliqués | APIs utilisées | Règles métier & Sécurité | État d'implémentation |
| :--- | :--- | :--- | :--- | :--- |
| **Authentification à double jeton** | `AppComponent`, `AuthService`, `RedisAuthService` | `POST /api/auth/login`<br>`POST /api/auth/refresh`<br>`POST /api/auth/logout` | Access Token 15 min, Refresh Token 30 min stocké dans Redis avec rotation atomique. Révocation complète au logout. | **Terminée (Validée)** |
| **Persistance PostgreSQL des sources** | `ExplorerController`, `QueryService`, `Postgres` | `GET /api/explorer/sources`<br>`POST /api/explorer/sources`<br>`DELETE /api/explorer/sources/{id}` | Sauvegarde automatique dans la table `data_sources`. Les sources déconnectées restent affichées. `UPSERT` en base. | **Terminée (Validée)** |
| **Diagnostic de connexion pas à pas** | `AppComponent`, `ExplorerController`, `QueryService` | `POST /api/explorer/sources/test` | Test séquentiel en 4 étapes : 1. Résolution hôte, 2. Port TCP, 3. Authentification, 4. Ouverture base. | **Terminée (Validée)** |
| **Explorateur de métadonnées** | `AppComponent`, `ExplorerController`, `QueryService` | `GET /api/explorer/{sgbd}/databases`<br>`GET /.../tables/{t}/schema`<br>`POST /.../table-data` | Lecture seule de métadonnées avec pagination (`limit`, `offset`) et sélection dynamique des colonnes. | **Terminée (Validée)** |
| **Pipeline d'Ingestion ETL Parquet**| `IngestionController`, `ingest_service.py`, `Ceph` | `POST /api/ingestion/extract`<br>`GET /api/ingestion/history` | Découpage en lots, conversion vectorielle PyArrow, compression Snappy, upload S3 et journalisation de durée. | **Terminée (Validée)** |
| **Verrou distribué anti-collision** | `IngestionController`, `RedisAuthService` | `POST /api/ingestion/extract` | Verrou Redis `lock:ingest:<table_name>` avec TTL de 300 s. Empêche 2 jobs concurrents (`HTTP 409 Conflict`). | **Terminée (Validée)** |
| **Compaction Apache Iceberg** | `DataController`, `QueryService`, `Trino` | `POST /api/iceberg/optimize` | Exécution sur Trino de `ALTER TABLE ... EXECUTE optimize` pour fusionner les petits fichiers Parquet sur Ceph S3. | **Terminée (Validée)** |
| **Sauvegarde Metastore (DRP)** | `scripts/backup_metastore.py`, `Ceph` | CLI / Script planifiable | Exécution de `pg_dump`, compression gzip en mémoire Python, upload sur S3 `backups/postgres/`, rétention 7 jours. | **Terminée (Validée)** |
| **Console SQL Multi-sources** | `AppComponent`, `DataController`, `Trino` | `POST /api/trino/query`<br>`GET /api/trino/cross-query` | Requêtes analytiques directes ou fédérées joignant plusieurs SGBD dans une même instruction SQL. | **Terminée (Validée)** |
| **Explorateur de stockage Ceph S3** | `AppComponent`, `IngestionController`, `Ceph` | `GET /api/ingestion/s3-files`<br>`GET /api/ingestion/preview-parquet` | Inspection directe des clés S3 et lecture du schéma interne des fichiers Parquet déposés. | **Terminée (Validée)** |

---

## 7. Authentification et sécurité

### 7.1 Processus d'authentification
1. L'utilisateur saisit son email et son mot de passe sur l'écran d'accueil inspiré de la charte moderne SaaS.
2. Le backend interroge la table `users` dans PostgreSQL.
3. Le mot de passe est vérifié à l'aide de l'algorithme de hachage robuste **BCrypt** (avec compatibilité ascendante pour les mots de passe de test historiques).
4. En cas de succès, le serveur génère deux jetons cryptographiques :
   - **Access Token (JWT)** : Jeton signé HMAC-SHA512 contenant l'identifiant utilisateur (`sub`), l'email, le nom, le rôle (`DATA_ENGINEER`), un identifiant unique de jeton (`jti`) et une expiration fixée à **15 minutes**.
   - **Refresh Token (JWT)** : Jeton signé contenant l'identifiant et une expiration fixée rigoureusement à **30 minutes**.
5. Le Refresh Token est simultanément persisté dans Redis sous la clé `auth:refresh:<userId>` avec un TTL strict de 1 800 secondes.

### 7.2 Révocation et Déconnexion
Lors d'une déconnexion (`POST /api/auth/logout`) :
- Le `jti` de l'Access Token actuel est extrait et consigné dans Redis sous la clé `auth:blacklist:<jti>` pour la durée restante de sa validité. Le filtre `JwtAuthenticationFilter` rejette tout jeton figurant dans cette liste noire.
- La clé `auth:refresh:<userId>` est immédiatement supprimée de Redis, interdisant toute génération ultérieure de nouveaux jetons d'accès.

### 7.3 Verrous distribués anti-collision d'écriture
Pour éviter toute corruption de données lors des extractions massives :
- Avant d'initier un job d'ingestion sur une table, le backend sollicite un verrou atomique Redis via la commande `SET lock:ingest:<tableName> <owner> NX EX 300`.
- Si le verrou existe déjà, l'API renvoie immédiatement une réponse `HTTP 409 Conflict` indiquant l'identifiant du job en cours.
- Dès que le job se termine (succès ou échec), le verrou est libéré dans le bloc `finally` de l'application.

---

## 8. Base de données et gestion des données

### 8.1 Modèle de Données Relationnel (PostgreSQL `app_db`)

Le diagramme entité-association ci-dessous illustre la structure des tables gérées dans PostgreSQL :

```mermaid
erDiagram
    USERS {
        int id PK
        string name
        string email UK
        string password
        string country
        timestamp created_at
    }

    DATA_SOURCES {
        string id PK
        string name UK
        string type
        string sgbd
        string host
        int port
        string database_name
        string username
        string status
        string status_label
        string status_desc
        string last_test
        string server_version
        int response_time_ms
        timestamp created_at
        timestamp updated_at
    }

    INGESTION_AUDIT {
        string job_id PK
        string source_table
        string target_s3_key
        int rows_extracted
        float size_mb
        float duration_seconds
        string status
        timestamp executed_at
    }

    USERS ||--o{ INGESTION_AUDIT : "déclenche"
```

### 8.2 Tables SQL Server et MariaDB
- **SQL Server (`app_db.dbo.orders`)** : Table transactionnelle de commandes comprenant `order_id` (PK Identity), `user_id`, `product_name`, `amount`, `order_date`.
- **MariaDB (`app_db.mariadb_products`)** : Table catalogue d'équipements informatiques comprenant `product_id` (PK Auto-increment), `product_code`, `product_name`, `category`, `price`, `stock_quantity`, `is_active`.
- **MariaDB (`app_db.mariadb_inventory`)** : Suivi des stocks par entrepôt lié par clé étrangère à `mariadb_products`.

---

## 9. Historique du développement et modifications effectuées

> **Note sur le gestionnaire de versions :** Aucun répertoire Git actif (`.git`) n'est présent à la racine du projet dans l'espace de travail. Les étapes suivantes ont été formellement reconstituées à partir des fichiers sources, des journaux d'exécution, des scripts d'initialisation et des modifications appliquées au fil des itérations.

### Chronologie des grandes étapes du projet

#### Étape 1 : Socle initial — Fédération Trino, PostgreSQL et SQL Server
- **Problème initial** : Nécessité de requêter conjointement les données clients dans PostgreSQL et les commandes dans SQL Server.
- **Solution** : Mise en place de `docker-compose.yml` avec Trino 444, les connecteurs `postgres.properties` et `sqlserver.properties`, et un backend Spring Boot exécutant des requêtes fédérées.

#### Étape 2 : Intégration du Stockage Distribué Ceph et du format Parquet
- **Problème initial** : Dépendance au stockage local et absence de solution colonnaire pour le traitement analytique de masse.
- **Solution** : Ajout du conteneur `quay.io/ceph/demo:latest-reef` avec passerelle S3 (port 8000). Développement du service d'ingestion Python `scripts/ingest_service.py` utilisant PyArrow pour transformer les tables SQL Server en fichiers Parquet compressés Snappy téléversés vers `s3://storage-bucket/datalake/`.

#### Étape 3 : Intégration de MariaDB et du catalogue Apache Iceberg
- **Problème initial** : Absence d'un catalogue moderne pour gérer les métadonnées de tables Lakehouse et besoin d'une troisième source transactionnelle.
- **Solution** : Déploiement de MariaDB 11 (port 3306) et du catalogue Apache Iceberg REST (`iceberg-rest:latest`). Configuration de `trino/etc/catalog/iceberg.properties` pour gérer les tables transactionnelles Iceberg stockées sur Ceph S3.

#### Étape 4 : Refonte ergonomique de l'interface et Wireframe SaaS
- **Problème initial** : Interface initiale orientée tableau brut ne reflétant pas les standards d'un produit SaaS moderne.
- **Solution** : Refonte totale d'Angular 18 inspirée des chartes Linear, Vercel et Supabase. Conception de la page d'authentification minimaliste centrée, de l'explorateur de sources avec filtres d'état et du tiroir de lignage de données.

#### Étape 5 : Persistance des sources de données dans PostgreSQL
- **Problème initial** : Les sources ajoutées via l'interface utilisateur disparaissaient à chaque redémarrage de conteneur car elles étaient stockées uniquement en mémoire Java (`ConcurrentHashMap`).
- **Solution** : Création de la table `data_sources` dans PostgreSQL `app_db`. Modification de `QueryService.java` pour initialiser, persister (`INSERT ... ON CONFLICT DO UPDATE`), mettre à jour le statut et supprimer les sources directement en base de données.

#### Étape 6 : Sécurisation d'entreprise via Redis, Spring Security & JWT
- **Problème initial** : Endpoints REST ouverts sans authentification, sessions volatiles et absence de mécanisme de révocation.
- **Solution** : Ajout du service `redis:7-alpine`. Intégration de `spring-boot-starter-security` et `jjwt 0.12.6`. Mise en œuvre d'une architecture stateless avec Access Token (15 min) et Refresh Token (ajusté à 30 min). Révocation instantanée via liste noire Redis.

#### Étape 7 : Verrou distribué anti-collision d'ingestion
- **Problème initial** : Risque d'écritures concurrentes concurrentes écrasant ou corrompant les fichiers Parquet dans Ceph S3 lors du déclenchement simultané de plusieurs jobs.
- **Solution** : Ajout dans `RedisAuthService.java` et `IngestionController.java` d'un verrou distribué atomique `SET NX EX` rejetant les requêtes concurrentes avec un code `HTTP 409 Conflict`.

#### Étape 8 : Compaction des fichiers Apache Iceberg & Disaster Recovery
- **Problème initial** : Accumulation de petits fichiers Parquet dégradant les performances Trino (*small files problem*) et absence de plan de sauvegarde de la base de métadonnées.
- **Solution** :
  - Création de l'endpoint `POST /api/iceberg/optimize` exécutant `ALTER TABLE iceberg.datalake.<table_name> EXECUTE optimize` sur Trino.
  - Écriture du script `scripts/backup_metastore.py` effectuant un dump compressé de PostgreSQL vers Ceph S3 avec rétention automatique sur 7 jours.

---

## 10. API et communication

### 10.1 Endpoints d'Authentification (`/api/auth`)

| Méthode | Endpoint | Corps de requête (JSON) | Code Succès | Authentification | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/login` | `{"email": "...", "password": "..."}` | `200 OK` | Public | Vérifie l'utilisateur, délivre Access Token (15m) et Refresh Token (30m). |
| `POST` | `/api/auth/register` | `{"name": "...", "email": "...", "password": "...", "country": "..."}` | `200 OK` | Public | Enregistre un nouvel utilisateur avec mot de passe haché BCrypt. |
| `POST` | `/api/auth/refresh` | `{"refreshToken": "..."}` | `200 OK` | Public | Valide le jeton dans Redis, effectue la rotation et délivre une nouvelle paire. |
| `POST` | `/api/auth/logout` | `{"userId": "..."}` | `200 OK` | Bearer Token | Blackliste l'Access Token dans Redis et purge le Refresh Token. |
| `GET` | `/api/auth/demo-accounts`| *Aucun* | `200 OK` | Public | Liste les comptes de démonstration pour tests rapides. |

### 10.2 Endpoints d'Exploration et Sources (`/api/explorer`)

| Méthode | Endpoint | Paramètres / Corps | Code Succès | Authentification | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/explorer/sources` | *Aucun* | `200 OK` | Bearer Token | Liste l'intégralité des sources configurées et persistées dans PostgreSQL. |
| `POST` | `/api/explorer/sources` | `{"name": "...", "type": "...", "host": "...", "port": 1433, ...}` | `200 OK` | Bearer Token | Enregistre ou met à jour une source de données en base (`UPSERT`). |
| `DELETE`| `/api/explorer/sources/{id}` | Path: `id` | `200 OK` | Bearer Token | Supprime définitivement la source de la base PostgreSQL. |
| `POST` | `/api/explorer/sources/{id}/disconnect` | Path: `id` | `200 OK` | Bearer Token | Marque la source comme déconnectée et ferme les connexions actives. |
| `POST` | `/api/explorer/sources/disconnect-all` | *Aucun* | `200 OK` | Bearer Token | Ferme et déconnecte l'ensemble des sources actives. |
| `POST` | `/api/explorer/sources/test` | `{"host": "...", "port": 5432, "database": "...", ...}` | `200 OK` | Bearer Token | Exécute le test de connectivité pas à pas (4 étapes). |
| `GET` | `/api/explorer/{sgbd}/databases` | Path: `sgbd` | `200 OK` | Bearer Token | Découvre la liste des bases de données d'un SGBD. |
| `GET` | `/api/explorer/{sgbd}/databases/{db}/tables` | Path: `sgbd`, `db` | `200 OK` | Bearer Token | Liste les tables présentes dans la base sélectionnée. |
| `GET` | `/api/explorer/{sgbd}/databases/{db}/tables/{t}/schema`| Query: `schema` (optionnel) | `200 OK` | Bearer Token | Profiling complet des colonnes, types SQL et clés d'une table. |
| `POST` | `/api/explorer/{sgbd}/databases/{db}/table-data` | `{"table": "...", "columns": [...], "limit": 50, "offset": 0}` | `200 OK` | Bearer Token | Prévisualisation paginée des données réelles de la table. |

### 10.3 Endpoints d'Ingestion & Requêtage Analytique (`/api/ingestion`, `/api/trino`, `/api/iceberg`)

| Méthode | Endpoint | Corps de requête (JSON) | Code Succès | Authentification | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/ingestion/extract` | `{"table": "orders", "format": "snappy"}` | `200 OK` / `409` | Bearer Token | Déclenche l'extraction ETL avec acquisition préalable du verrou Redis. |
| `GET` | `/api/ingestion/history` | *Aucun* | `200 OK` | Bearer Token | Récupère l'historique complet et les métriques des extractions. |
| `GET` | `/api/ingestion/s3-files` | Query: `prefix`, `bucket` | `200 OK` | Bearer Token | Liste les fichiers Parquet déposés dans le stockage Ceph S3. |
| `GET` | `/api/ingestion/preview-parquet`| Query: `key`, `bucket` | `200 OK` | Bearer Token | Lit le schéma et les premières lignes d'un fichier Parquet S3. |
| `POST` | `/api/iceberg/optimize` | `{"table": "orders_iceberg"}` | `200 OK` | Bearer Token | Exécute la compaction des petits fichiers Parquet via Trino. |
| `GET` | `/api/trino/cross-query` | *Aucun* | `200 OK` | Bearer Token | Exécute la requête fédérée native joignant Postgres et SQL Server. |
| `POST` | `/api/trino/query` | `{"query": "SELECT ..."}` | `200 OK` | Bearer Token | Exécute une requête SQL ad-hoc multi-sources sur Trino. |
| `GET` | `/api/status` | *Aucun* | `200 OK` | Public | Vérification de santé en temps réel de tous les conteneurs. |

---

## 11. Tests et qualité du code

### 11.1 Stratégie de tests
- **Tests unitaires et de compilation** : Intégrés au cycle de build Maven multi-stage (`mvn clean package -DskipTests` pour les builds rapides de conteneurs, vérifiable via la suite JUnit standard).
- **Tests d'intégration end-to-end (`test_pipeline.py`)** : Script automatisé validant la chaîne complète :
  1. Rejet de requête non authentifiée (`HTTP 403`).
  2. Connexion et délivrance des tokens JWT + Refresh Token.
  3. Requête avec Bearer token validant la persistance des 7 sources.
  4. Rotation de token via l'API refresh.
  5. Déclenchement de la compaction Iceberg sur Trino (validée en 13,2 s).
  6. Collision d'ingestion sous verrou Redis (`HTTP 409 Conflict`).
  7. Sauvegarde Disaster Recovery PostgreSQL vers S3.

### 11.2 Gestion des erreurs
- Contrôleur global `GlobalExceptionHandler` interceptant les exceptions `SQLException`, `IllegalArgumentException` et `Exception` générales pour retourner des structures JSON explicites sans fuite de stack trace interne.

---

## 12. Déploiement et configuration

### 12.1 Prérequis système
- **Système d'exploitation** : Windows 10/11 (avec WSL2 / Docker Desktop) ou Linux (Ubuntu 22.04+ recommandé).
- **Ressources matérielles recommandées** :
  - Processeur : 4 cœurs minimum (8 cœurs recommandés pour Trino + Ceph).
  - Mémoire vive : 8 Go minimum (16 Go recommandé).
  - Espace disque : 20 Go d'espace disponible.
- **Logiciels requis** : Docker Engine 24+ et Docker Compose v2+.

### 12.2 Variables d'environnement (`.env`)
Les variables sont définies dans le fichier `.env` à la racine (les valeurs confidentielles réelles ne doivent pas être versionnées dans un dépôt public) :

```bash
# PostgreSQL Metastore
POSTGRES_DB=app_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=<DEFINI_DANS_ENV>

# Microsoft SQL Server 2022
SQLSERVER_PASSWORD=<DEFINI_DANS_ENV>
SQLSERVER_DB=app_db

# MariaDB 11
MARIADB_ROOT_PASSWORD=<DEFINI_DANS_ENV>
MARIADB_DATABASE=app_db
MARIADB_USER=maria_user
MARIADB_PASSWORD=<DEFINI_DANS_ENV>

# Ceph Storage S3
CEPH_DEMO_UID=admin
CEPH_ACCESS_KEY=<DEFINI_DANS_ENV>
CEPH_SECRET_KEY=<DEFINI_DANS_ENV>
CEPH_BUCKET=storage-bucket

# Redis & Sécurité JWT
REDIS_PORT=6379
REDIS_PASSWORD=<DEFINI_DANS_ENV>
JWT_SECRET=<DEFINI_DANS_ENV>
JWT_ACCESS_EXPIRATION_MS=900000     # 15 minutes
JWT_REFRESH_EXPIRATION_MS=1800000   # 30 minutes
```

### 12.3 Procédure de déploiement pas à pas

1. **Cloner ou ouvrir le projet** :
   ```bash
   cd c:\projet_stockage_distibuer
   ```

2. **Générer et démarrer l'ensemble des conteneurs** :
   ```bash
   docker compose up -d --build
   ```

3. **Vérifier la santé des conteneurs** :
   ```bash
   docker compose ps
   ```
   *Tous les conteneurs (`postgres`, `sqlserver`, `mariadb`, `redis`, `ceph`, `trino`, `iceberg-rest`, `ingestion-service`, `backend`, `frontend`) doivent afficher le statut `Up` (et `healthy` pour ceux dotés d'un healthcheck).*

4. **Accéder à l'application** :
   - Ouvrir un navigateur sur **`http://localhost:4200`**.
   - Se connecter avec les identifiants administrateur : `admin@cluster.local` / `password123`.

---

## 13. Difficultés rencontrées et solutions apportées

### 13.1 Volatilité des sources de données
- **Origine** : Les sources ajoutées dynamiquement étaient stockées dans une collection en mémoire vive Java.
- **Impact** : Chaque redémarrage de conteneur effaçait les connexions saisies.
- **Solution** : Création de la table `data_sources` dans PostgreSQL avec mapping JDBC bidirectionnel dans `QueryService.java`. Les sources sont désormais conservées indéfiniment.

### 13.2 Erreur JDBC sur la compaction Iceberg
- **Origine** : L'instruction `ALTER TABLE iceberg.datalake.orders_iceberg EXECUTE optimize` était transmise à Trino via la méthode `stmt.executeQuery()`. Trino renvoyait l'erreur `Prepared SQL statement is not a query`.
- **Impact** : Impossible d'exécuter l'optimisation des fichiers Parquet depuis l'API backend.
- **Solution** : Remplacement par `stmt.execute(sql)` adapté aux commandes DDL/Maintenance sans jeu de résultats direct.

### 13.3 Manque d'utilitaire externe `gzip` sous Windows
- **Origine** : Le script de sauvegarde `backup_metastore.py` utilisait initialement une commande shell avec tube `| gzip`. Sous Windows sans bash/gzip installé, la sauvegarde échouait.
- **Impact** : Rupture du plan Disaster Recovery hors conteneur.
- **Solution** : Réécriture du compresseur en utilisant le module Python standard natif `gzip`, garantissant une exécution 100 % multiplateforme.

### 13.4 Échecs de résolution DNS interne entre conteneurs
- **Origine** : Les liaisons inter-services (`ingestion-service` vers `ceph`) utilisaient des adresses IP locales dynamiques.
- **Impact** : Erreurs réseau intermittentes au démarrage.
- **Solution** : Configuration explicite d'un réseau pont Docker partagé (`app-network`) avec résolution de noms d'hôtes DNS internes (`ceph:8000`, `postgres:5432`, `trino:8080`, `redis:6379`).

---

## 14. État actuel du projet

### 14.1 Composants opérationnels
- ✅ **Frontend Angular 18** : Interface moderne SaaS réactive, design épuré, navigation fluide par onglets, formulaires validés, intercepteur JWT automatique.
- ✅ **Backend Spring Boot 3** : Contrôleurs REST complets, sécurité JWT avec filtre stateless, pools HikariCP résilients.
- ✅ **Infrastructure Redis 7** : Gestion des sessions, révocation immédiate, expiration TTL de 30 min pour les Refresh Tokens et verrous anti-conflits.
- ✅ **Persistance PostgreSQL** : Conservation permanente des utilisateurs, des rôles et des sources de données.
- ✅ **Moteur Trino 444** : Requêtes fédérées cross-database opérationnelles (PostgreSQL, SQL Server, MariaDB, Ceph S3, Iceberg).
- ✅ **Stockage Ceph Reef & S3** : Passerelle RADOS Gateway fonctionnelle, bucket `storage-bucket` initialisé.
- ✅ **Pipeline d'ingestion ETL** : Service Python PyArrow / Snappy Parquet autonome avec journalisation d'audit.
- ✅ **Compaction Iceberg** : Endpoint de maintenance actif réduisant l'empreinte disque et accélérant les lectures.
- ✅ **Disaster Recovery** : Script de sauvegarde testé avec succès avec archive uploadée sur S3.

### 14.2 Dettes techniques et limitations actuelles
- **Mono-nœud** : Les composants Ceph et Trino tournent en conteneur unique (mode *demo / standalone*), ce qui est adapté au développement et à la pré-production mais nécessite un déploiement Kubernetes (ex: Helm charts / Rook-Ceph) pour de la haute disponibilité multi-serveurs.
- **SSL / TLS interne** : Les communications sur le réseau pont Docker interne se font en clair (HTTP / JDBC direct sans TLS mutuel).

---

## 15. Perspectives et améliorations futures

Les fonctionnalités suivantes représentent des axes d'évolution naturels pour le projet :

1. **Observabilité & Métriques avancées** :
   - Intégration de Prometheus et Grafana pour surveiller la consommation mémoire des pools HikariCP, la latence des requêtes Trino et le débit d'écriture sur Ceph.
2. **Orchestration de Workflows (Apache Airflow / Dagster)** :
   - Remplacement des déclenchements d'ingestion ponctuels par des graphes acycliques dirigés (DAGs) planifiés pour l'extraction incrémentale continue.
3. **Contrôle d'accès à grain fin (Apache Ranger)** :
   - Masquage dynamique de données (*data masking*) et filtrage par ligne/colonne selon les habilitations des utilisateurs.
4. **Catalogue de métadonnées d'entreprise (DataHub / OpenMetadata)** :
   - Synchronisation automatique du lignage des données (*data lineage*) vers un catalogue de gouvernance ouvert.
5. **Déploiement Kubernetes (K8s)** :
   - Création des manifestes et des charts Helm pour orchestrer le cluster avec mise à l'échelle automatique des workers Trino en fonction de la charge analytique.

---

## 16. Conclusion

Le projet **Data Platform** constitue une implémentation exemplaire d'une infrastructure moderne de **Lakehouse distribué**. En combinant des technologies de référence de l'écosystème Open-Source (Trino, Ceph, Apache Iceberg, Spring Boot, Angular, Redis, PostgreSQL), la plateforme réussit le pari de :
- Briser les silos de données en permettant des analyses fédérées instantanées sans duplication superflue.
- Offrir une gouvernance sécurisée de niveau entreprise grâce à des mécanismes d'authentification modernes (JWT, rotation Refresh Token 30 min, verrous distribués Redis).
- Assurer la souveraineté et la pérennité du stockage de données volumineuses via le format standard Apache Parquet et l'API S3.

L'environnement est entièrement reproductible, autonome, documenté et prêt pour les phases de démonstration, de validation d'ingénierie et d'évolution vers une architecture de production distribuée.
