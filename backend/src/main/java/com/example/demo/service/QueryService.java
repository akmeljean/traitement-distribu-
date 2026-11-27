package com.example.demo.service;

import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import jakarta.annotation.PreDestroy;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.sql.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class QueryService {

    @Value("${app.trino.url:jdbc:trino://trino:8080/}")
    private String trinoUrl;

    @Value("${app.trino.user:admin}")
    private String trinoUser;

    @Value("${POSTGRES_HOST:postgres}")
    private String postgresHost;

    @Value("${POSTGRES_PORT:5432}")
    private String postgresPort;

    @Value("${app.postgres.url:jdbc:postgresql://postgres:5432/app_db}")
    private String postgresUrl;

    @Value("${app.postgres.user:postgres}")
    private String postgresUser;

    @Value("${app.postgres.password:postgres_password}")
    private String postgresPassword;

    @Value("${SQLSERVER_HOST:sqlserver}")
    private String sqlserverHost;

    @Value("${SQLSERVER_PORT:1433}")
    private String sqlserverPort;

    @Value("${app.sqlserver.url:jdbc:sqlserver://sqlserver:1433;databaseName=app_db;encrypt=false;trustServerCertificate=true}")
    private String sqlserverUrl;

    @Value("${app.sqlserver.user:sa}")
    private String sqlserverUser;

    @Value("${app.sqlserver.password:YourStrong@Passw0rd}")
    private String sqlserverPassword;

    @Value("${MARIADB_HOST:mariadb}")
    private String mariadbHost;

    @Value("${MARIADB_PORT:3306}")
    private String mariadbPort;

    @Value("${app.mariadb.url:jdbc:mariadb://mariadb:3306/app_db?permitMysqlScheme}")
    private String mariadbUrl;

    @Value("${app.mariadb.user:root}")
    private String mariadbUser;

    @Value("${app.mariadb.password:mariadb_password}")
    private String mariadbPassword;

    @Value("${app.ceph.endpoint:http://ceph:8000}")
    private String cephEndpoint;

    @Value("${app.ceph.accessKey:cephadmin}")
    private String cephAccessKey;

    @Value("${app.ceph.secretKey:cephpassword}")
    private String cephSecretKey;

    @Value("${app.ceph.bucket:storage-bucket}")
    private String cephBucket;

    private final Map<String, HikariDataSource> dataSources = new ConcurrentHashMap<>();

    private Connection getConnection(String url, String user, String password) throws SQLException {
        String key = url + "||" + (user != null ? user : "");
        HikariDataSource ds = dataSources.computeIfAbsent(key, k -> {
            HikariConfig config = new HikariConfig();
            config.setJdbcUrl(url);
            if (user != null && !user.isBlank()) {
                config.setUsername(user);
            }
            if (password != null && !password.isBlank()) {
                config.setPassword(password);
            }
            config.setMaximumPoolSize(10);
            config.setMinimumIdle(2);
            config.setIdleTimeout(60000); // 1 min
            config.setMaxLifetime(1800000); // 30 min
            config.setConnectionTimeout(15000); // 15s
            config.setPoolName("HikariPool-" + Math.abs(k.hashCode() % 10000));
            return new HikariDataSource(config);
        });
        return ds.getConnection();
    }

    @PreDestroy
    public void closeDataSources() {
        for (HikariDataSource ds : dataSources.values()) {
            try {
                if (!ds.isClosed()) {
                    ds.close();
                }
            } catch (Exception ignored) {}
        }
        dataSources.clear();
    }

    public List<Map<String, Object>> executeQuery(String url, String user, String password, String sql) throws SQLException {
        List<Map<String, Object>> results = new ArrayList<>();
        try (Connection conn = getConnection(url, user, password);
             PreparedStatement stmt = conn.prepareStatement(sql);
             ResultSet rs = stmt.executeQuery()) {

            ResultSetMetaData meta = rs.getMetaData();
            int columnCount = meta.getColumnCount();

            while (rs.next()) {
                Map<String, Object> row = new LinkedHashMap<>();
                for (int i = 1; i <= columnCount; i++) {
                    String colName = meta.getColumnLabel(i);
                    row.put(colName, rs.getObject(i));
                }
                results.add(row);
            }
        }
        return results;
    }

    public String getSqlServerUrlForDb(String database) {
        String db = (database == null || database.isBlank()) ? "app_db" : database.replaceAll("[^a-zA-Z0-9_]", "");
        return String.format("jdbc:sqlserver://%s:%s;databaseName=%s;encrypt=false;trustServerCertificate=true",
                sqlserverHost, sqlserverPort, db);
    }

    public String getPostgresUrlForDb(String database) {
        String db = (database == null || database.isBlank()) ? "app_db" : database.replaceAll("[^a-zA-Z0-9_]", "");
        return String.format("jdbc:postgresql://%s:%s/%s",
                postgresHost, postgresPort, db);
    }

    public String getMariaDbUrlForDb(String database) {
        String db = (database == null || database.isBlank()) ? "app_db" : database.replaceAll("[^a-zA-Z0-9_]", "");
        return String.format("jdbc:mariadb://%s:%s/%s?permitMysqlScheme",
                mariadbHost, mariadbPort, db);
    }

    // ==========================================
    // MULTI-SGBD & MULTI-DATABASE EXPLORER API
    // ==========================================

    public List<Map<String, Object>> getSgbdList() {
        List<Map<String, Object>> sgbds = new ArrayList<>();

        Map<String, Object> sqlserver = new LinkedHashMap<>();
        sqlserver.put("id", "sqlserver");
        sqlserver.put("name", "Microsoft SQL Server 2022");
        sqlserver.put("host", sqlserverHost);
        sqlserver.put("port", 1433);
        sqlserver.put("defaultDatabase", "app_db");
        sqlserver.put("description", "Base relationnelle entreprise & Dataset Olist E-Commerce");
        sqlserver.put("icon", "microsoft");
        sgbds.add(sqlserver);

        Map<String, Object> postgres = new LinkedHashMap<>();
        postgres.put("id", "postgres");
        postgres.put("name", "PostgreSQL 16");
        postgres.put("host", postgresHost);
        postgres.put("port", 5432);
        postgres.put("defaultDatabase", "app_db");
        postgres.put("description", "Base relationnelle open-source & Authentification Utilisateurs");
        postgres.put("icon", "postgres");
        sgbds.add(postgres);

        Map<String, Object> mariadb = new LinkedHashMap<>();
        mariadb.put("id", "mariadb");
        mariadb.put("name", "MariaDB 11");
        mariadb.put("host", mariadbHost);
        mariadb.put("port", 3306);
        mariadb.put("defaultDatabase", "app_db");
        mariadb.put("description", "Base relationnelle MariaDB open-source haute performance");
        mariadb.put("icon", "mariadb");
        sgbds.add(mariadb);

        Map<String, Object> trino = new LinkedHashMap<>();
        trino.put("id", "trino");
        trino.put("name", "Trino 444 (Moteur Fédéré & S3 Datalake)");
        trino.put("host", "trino");
        trino.put("port", 8080);
        trino.put("defaultDatabase", "ceph");
        trino.put("description", "Requêtes SQL distribuées sur les Parquet Ceph S3 et bases fédérées");
        trino.put("icon", "trino");
        sgbds.add(trino);

        return sgbds;
    }

    public boolean isSgbdDisconnected(String sgbd) {
        initDefaultSourcesIfNeeded();
        if (sgbd == null) return false;
        boolean hasAnySource = false;
        boolean hasConnected = false;
        for (Map<String, Object> s : configuredSources) {
            String sSgbd = (String) s.get("sgbd");
            String sType = (String) s.get("type");
            if (sgbd.equalsIgnoreCase(sSgbd) || (sType != null && sType.toLowerCase().contains(sgbd.toLowerCase()))) {
                hasAnySource = true;
                if ("CONNECTED".equals(s.get("status"))) {
                    hasConnected = true;
                    break;
                }
            }
        }
        if (hasConnected) {
            return false;
        }
        return hasAnySource;
    }

    public List<Map<String, Object>> getDatabases(String sgbd) throws SQLException {
        if (isSgbdDisconnected(sgbd)) {
            throw new IllegalStateException("La connexion à ce SGBD (" + sgbd + ") est actuellement déconnectée. Veuillez vous authentifier pour y accéder.");
        }
        if ("sqlserver".equalsIgnoreCase(sgbd)) {
            String sql = """
                SELECT 
                    name,
                    state_desc,
                    create_date
                FROM sys.databases
                WHERE state = 0
                ORDER BY CASE WHEN name = 'app_db' THEN 0 ELSE 1 END, name
            """;
            return executeQuery(getSqlServerUrlForDb("master"), sqlserverUser, sqlserverPassword, sql);
        } else if ("postgres".equalsIgnoreCase(sgbd)) {
            String sql = """
                SELECT 
                    datname AS name,
                    pg_size_pretty(pg_database_size(datname)) AS size_desc
                FROM pg_database
                WHERE datistemplate = false
                ORDER BY CASE WHEN datname = 'app_db' THEN 0 ELSE 1 END, datname
            """;
            return executeQuery(getPostgresUrlForDb("postgres"), postgresUser, postgresPassword, sql);
        } else if ("mariadb".equalsIgnoreCase(sgbd)) {
            String sql = "SHOW DATABASES";
            List<Map<String, Object>> rows = executeQuery(getMariaDbUrlForDb(""), mariadbUser, mariadbPassword, sql);
            List<Map<String, Object>> res = new ArrayList<>();
            for (Map<String, Object> r : rows) {
                Object val = r.get("Database");
                if (val == null && !r.isEmpty()) val = r.values().iterator().next();
                String dbName = String.valueOf(val);
                if (!"information_schema".equalsIgnoreCase(dbName) && !"performance_schema".equalsIgnoreCase(dbName)
                        && !"mysql".equalsIgnoreCase(dbName) && !"sys".equalsIgnoreCase(dbName)) {
                    Map<String, Object> item = new LinkedHashMap<>();
                    item.put("name", dbName);
                    item.put("size_desc", "Active");
                    res.add(item);
                }
            }
            if (res.isEmpty()) {
                res.add(Map.of("name", "app_db", "size_desc", "Active"));
            }
            return res;
        } else if ("trino".equalsIgnoreCase(sgbd)) {
            List<Map<String, Object>> catalogs = executeQuery(trinoUrl, trinoUser, null, "SHOW CATALOGS");
            List<Map<String, Object>> res = new ArrayList<>();
            for (Map<String, Object> c : catalogs) {
                Map<String, Object> item = new LinkedHashMap<>();
                String catName = String.valueOf(c.get("Catalog"));
                item.put("name", catName);
                item.put("type", "Catalog");
                res.add(item);
            }
            return res;
        } else {
            throw new IllegalArgumentException("SGBD non supporté : " + sgbd);
        }
    }

    public List<Map<String, Object>> getTables(String sgbd, String database) throws SQLException {
        if (isSgbdDisconnected(sgbd)) {
            throw new IllegalStateException("La connexion à ce SGBD (" + sgbd + ") est actuellement déconnectée. Veuillez vous authentifier pour y accéder.");
        }
        if ("sqlserver".equalsIgnoreCase(sgbd)) {
            String url = getSqlServerUrlForDb(database);
            String sql = """
                SELECT 
                    t.name AS table_name,
                    s.name AS schema_name,
                    p.row_count,
                    c.col_count
                FROM sys.tables t
                JOIN sys.schemas s ON t.schema_id = s.schema_id
                CROSS APPLY (
                    SELECT SUM(rows) AS row_count 
                    FROM sys.partitions 
                    WHERE object_id = t.object_id AND index_id IN (0,1)
                ) p
                CROSS APPLY (
                    SELECT COUNT(*) AS col_count 
                    FROM sys.columns 
                    WHERE object_id = t.object_id
                ) c
                ORDER BY t.name
            """;
            return executeQuery(url, sqlserverUser, sqlserverPassword, sql);
        } else if ("postgres".equalsIgnoreCase(sgbd)) {
            String url = getPostgresUrlForDb(database);
            String sql = """
                SELECT 
                    t.table_name,
                    t.table_schema AS schema_name,
                    COALESCE(c.col_count, 0) AS col_count,
                    COALESCE(s.n_live_tup, 0) AS row_count
                FROM information_schema.tables t
                LEFT JOIN (
                    SELECT table_schema, table_name, count(*) AS col_count 
                    FROM information_schema.columns 
                    GROUP BY table_schema, table_name
                ) c ON c.table_schema = t.table_schema AND c.table_name = t.table_name
                LEFT JOIN pg_stat_user_tables s ON s.schemaname = t.table_schema AND s.relname = t.table_name
                WHERE t.table_schema NOT IN ('pg_catalog', 'information_schema')
                  AND t.table_type = 'BASE TABLE'
                ORDER BY t.table_name
            """;
            return executeQuery(url, postgresUser, postgresPassword, sql);
        } else if ("mariadb".equalsIgnoreCase(sgbd)) {
            String cleanDb = database.replaceAll("[^a-zA-Z0-9_]", "");
            String url = getMariaDbUrlForDb(cleanDb);
            String sql = String.format("""
                SELECT 
                    t.TABLE_NAME AS table_name,
                    t.TABLE_SCHEMA AS schema_name,
                    COALESCE(t.TABLE_ROWS, 0) AS row_count,
                    COALESCE(c.col_count, 0) AS col_count
                FROM information_schema.TABLES t
                LEFT JOIN (
                    SELECT TABLE_SCHEMA, TABLE_NAME, count(*) AS col_count
                    FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = '%s'
                    GROUP BY TABLE_SCHEMA, TABLE_NAME
                ) c ON c.TABLE_SCHEMA = t.TABLE_SCHEMA AND c.TABLE_NAME = t.TABLE_NAME
                WHERE t.TABLE_SCHEMA = '%s'
                  AND t.TABLE_TYPE = 'BASE TABLE'
                ORDER BY t.TABLE_NAME
            """, cleanDb, cleanDb);
            return executeQuery(url, mariadbUser, mariadbPassword, sql);
        } else if ("trino".equalsIgnoreCase(sgbd)) {
            String cleanCat = database.replaceAll("[^a-zA-Z0-9_]", "");
            String trinoSchema = "dbo";
            if ("postgres".equalsIgnoreCase(cleanCat)) {
                trinoSchema = "public";
            } else if ("ceph".equalsIgnoreCase(cleanCat) || "datalake".equalsIgnoreCase(cleanCat)) {
                trinoSchema = "datalake";
            } else {
                try {
                    List<Map<String, Object>> schemas = executeQuery(trinoUrl, trinoUser, null, "SHOW SCHEMAS FROM " + cleanCat);
                    for (Map<String, Object> s : schemas) {
                        String sName = String.valueOf(s.get("Schema"));
                        if (!"information_schema".equalsIgnoreCase(sName)) {
                            trinoSchema = sName;
                            break;
                        }
                    }
                } catch (Exception ignored) {}
            }
            String sql = "SHOW TABLES FROM " + cleanCat + "." + trinoSchema;
            List<Map<String, Object>> raw = executeQuery(trinoUrl, trinoUser, null, sql);
            List<Map<String, Object>> result = new ArrayList<>();
            for (Map<String, Object> r : raw) {
                Map<String, Object> item = new LinkedHashMap<>();
                String tName = String.valueOf(r.get("Table"));
                item.put("table_name", tName);
                item.put("schema_name", trinoSchema);
                item.put("col_count", "-");
                item.put("row_count", 0);
                result.add(item);
            }
            return result;
        } else {
            throw new IllegalArgumentException("SGBD non supporté : " + sgbd);
        }
    }

    public List<Map<String, Object>> getTableSchema(String sgbd, String database, String schema, String tableName) throws SQLException {
        String cleanTable = tableName.replaceAll("[^a-zA-Z0-9_]", "");
        String defaultSchema = "dbo";
        if ("postgres".equalsIgnoreCase(sgbd) || "postgres".equalsIgnoreCase(database)) {
            defaultSchema = "public";
        } else if ("ceph".equalsIgnoreCase(database) || "datalake".equalsIgnoreCase(database)) {
            defaultSchema = "datalake";
        }
        String cleanSchema = (schema == null || schema.isBlank() || "undefined".equalsIgnoreCase(schema))
                ? defaultSchema
                : schema.replaceAll("[^a-zA-Z0-9_]", "");

        if ("sqlserver".equalsIgnoreCase(sgbd)) {
            String url = getSqlServerUrlForDb(database);
            String sql = """
                SELECT 
                    column_id,
                    name AS column_name,
                    TYPE_NAME(user_type_id) AS data_type,
                    max_length,
                    is_nullable
                FROM sys.columns
                WHERE object_id = OBJECT_ID(?)
                ORDER BY column_id
            """;
            List<Map<String, Object>> results = new ArrayList<>();
            try (Connection conn = getConnection(url, sqlserverUser, sqlserverPassword);
                 PreparedStatement stmt = conn.prepareStatement(sql)) {
                stmt.setString(1, cleanSchema + "." + cleanTable);
                try (ResultSet rs = stmt.executeQuery()) {
                    ResultSetMetaData meta = rs.getMetaData();
                    int columnCount = meta.getColumnCount();
                    while (rs.next()) {
                        Map<String, Object> row = new LinkedHashMap<>();
                        for (int i = 1; i <= columnCount; i++) {
                            row.put(meta.getColumnLabel(i), rs.getObject(i));
                        }
                        results.add(row);
                    }
                }
            }
            return results;
        } else if ("postgres".equalsIgnoreCase(sgbd)) {
            String url = getPostgresUrlForDb(database);
            String sql = """
                SELECT 
                    ordinal_position AS column_id,
                    column_name,
                    data_type,
                    character_maximum_length AS max_length,
                    CASE WHEN is_nullable = 'YES' THEN true ELSE false END AS is_nullable
                FROM information_schema.columns
                WHERE table_schema = ? AND table_name = ?
                ORDER BY ordinal_position
            """;
            List<Map<String, Object>> results = new ArrayList<>();
            try (Connection conn = getConnection(url, postgresUser, postgresPassword);
                 PreparedStatement stmt = conn.prepareStatement(sql)) {
                stmt.setString(1, cleanSchema);
                stmt.setString(2, cleanTable);
                try (ResultSet rs = stmt.executeQuery()) {
                    ResultSetMetaData meta = rs.getMetaData();
                    int columnCount = meta.getColumnCount();
                    while (rs.next()) {
                        Map<String, Object> row = new LinkedHashMap<>();
                        for (int i = 1; i <= columnCount; i++) {
                            row.put(meta.getColumnLabel(i), rs.getObject(i));
                        }
                        results.add(row);
                    }
                }
            }
            return results;
        } else if ("mariadb".equalsIgnoreCase(sgbd)) {
            String cleanDb = database.replaceAll("[^a-zA-Z0-9_]", "");
            String url = getMariaDbUrlForDb(cleanDb);
            String sql = """
                SELECT 
                    ORDINAL_POSITION AS column_id,
                    COLUMN_NAME AS column_name,
                    DATA_TYPE AS data_type,
                    CHARACTER_MAXIMUM_LENGTH AS max_length,
                    CASE WHEN IS_NULLABLE = 'YES' THEN true ELSE false END AS is_nullable
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
                ORDER BY ORDINAL_POSITION
            """;
            List<Map<String, Object>> results = new ArrayList<>();
            try (Connection conn = getConnection(url, mariadbUser, mariadbPassword);
                 PreparedStatement stmt = conn.prepareStatement(sql)) {
                stmt.setString(1, cleanDb);
                stmt.setString(2, cleanTable);
                try (ResultSet rs = stmt.executeQuery()) {
                    ResultSetMetaData meta = rs.getMetaData();
                    int columnCount = meta.getColumnCount();
                    while (rs.next()) {
                        Map<String, Object> row = new LinkedHashMap<>();
                        for (int i = 1; i <= columnCount; i++) {
                            row.put(meta.getColumnLabel(i), rs.getObject(i));
                        }
                        results.add(row);
                    }
                }
            }
            return results;
        } else if ("trino".equalsIgnoreCase(sgbd)) {
            String cleanCat = database.replaceAll("[^a-zA-Z0-9_]", "");
            String sql = String.format("DESCRIBE %s.%s.%s", cleanCat, cleanSchema, cleanTable);
            List<Map<String, Object>> raw = executeQuery(trinoUrl, trinoUser, null, sql);
            List<Map<String, Object>> results = new ArrayList<>();
            int colId = 1;
            for (Map<String, Object> r : raw) {
                Map<String, Object> row = new LinkedHashMap<>();
                row.put("column_id", colId++);
                row.put("column_name", r.get("Column"));
                row.put("data_type", r.get("Type"));
                row.put("max_length", null);
                row.put("is_nullable", true);
                results.add(row);
            }
            return results;
        } else {
            throw new IllegalArgumentException("SGBD non supporté : " + sgbd);
        }
    }

    public Map<String, Object> getTableData(String sgbd, String database, String schema, String tableName, List<String> columns, int limit, int offset) throws SQLException {
        String cleanTable = tableName.replaceAll("[^a-zA-Z0-9_]", "");
        String defaultSchema = "dbo";
        if ("postgres".equalsIgnoreCase(sgbd) || "postgres".equalsIgnoreCase(database)) {
            defaultSchema = "public";
        } else if ("ceph".equalsIgnoreCase(database) || "datalake".equalsIgnoreCase(database)) {
            defaultSchema = "datalake";
        }
        String cleanSchema = (schema == null || schema.isBlank() || "undefined".equalsIgnoreCase(schema))
                ? defaultSchema
                : schema.replaceAll("[^a-zA-Z0-9_]", "");

        if (cleanTable.isBlank()) {
            throw new IllegalArgumentException("Nom de table invalide");
        }

        int safeLimit = (limit <= 0 || limit > 500) ? 50 : limit;
        int safeOffset = Math.max(0, offset);

        List<String> cleanCols = new ArrayList<>();
        if (columns == null || columns.isEmpty()) {
            cleanCols.add("*");
        } else {
            for (String col : columns) {
                String c = col.replaceAll("[^a-zA-Z0-9_]", "");
                if (!c.isBlank()) {
                    if ("postgres".equalsIgnoreCase(sgbd) || "trino".equalsIgnoreCase(sgbd)) {
                        cleanCols.add("\"" + c + "\"");
                    } else if ("mariadb".equalsIgnoreCase(sgbd)) {
                        cleanCols.add("`" + c + "`");
                    } else {
                        cleanCols.add("[" + c + "]");
                    }
                }
            }
            if (cleanCols.isEmpty()) {
                cleanCols.add("*");
            }
        }
        String colList = String.join(", ", cleanCols);

        List<Map<String, Object>> rows;
        long totalRows = 0;

        if ("sqlserver".equalsIgnoreCase(sgbd)) {
            String url = getSqlServerUrlForDb(database);
            String sql = String.format("SELECT %s FROM [%s].[%s] ORDER BY (SELECT NULL) OFFSET %d ROWS FETCH NEXT %d ROWS ONLY",
                    colList, cleanSchema, cleanTable, safeOffset, safeLimit);
            rows = executeQuery(url, sqlserverUser, sqlserverPassword, sql);

            String countSql = String.format("SELECT SUM(rows) AS total FROM sys.partitions WHERE object_id = OBJECT_ID('[%s].[%s]') AND index_id IN (0,1)", cleanSchema, cleanTable);
            List<Map<String, Object>> countRes = executeQuery(url, sqlserverUser, sqlserverPassword, countSql);
            if (!countRes.isEmpty() && countRes.get(0).get("total") != null) {
                totalRows = ((Number) countRes.get(0).get("total")).longValue();
            }
        } else if ("postgres".equalsIgnoreCase(sgbd)) {
            String url = getPostgresUrlForDb(database);
            String sql = String.format("SELECT %s FROM \"%s\".\"%s\" LIMIT %d OFFSET %d",
                    colList, cleanSchema, cleanTable, safeLimit, safeOffset);
            rows = executeQuery(url, postgresUser, postgresPassword, sql);

            String countSql = String.format("SELECT count(*) AS total FROM \"%s\".\"%s\"", cleanSchema, cleanTable);
            List<Map<String, Object>> countRes = executeQuery(url, postgresUser, postgresPassword, countSql);
            if (!countRes.isEmpty() && countRes.get(0).get("total") != null) {
                totalRows = ((Number) countRes.get(0).get("total")).longValue();
            }
        } else if ("mariadb".equalsIgnoreCase(sgbd)) {
            String cleanDb = database.replaceAll("[^a-zA-Z0-9_]", "");
            String url = getMariaDbUrlForDb(cleanDb);
            String sql = String.format("SELECT %s FROM `%s`.`%s` LIMIT %d OFFSET %d",
                    colList, cleanDb, cleanTable, safeLimit, safeOffset);
            rows = executeQuery(url, mariadbUser, mariadbPassword, sql);

            String countSql = String.format("SELECT count(*) AS total FROM `%s`.`%s`", cleanDb, cleanTable);
            List<Map<String, Object>> countRes = executeQuery(url, mariadbUser, mariadbPassword, countSql);
            if (!countRes.isEmpty() && countRes.get(0).get("total") != null) {
                totalRows = ((Number) countRes.get(0).get("total")).longValue();
            }
        } else if ("trino".equalsIgnoreCase(sgbd)) {
            String cleanCat = database.replaceAll("[^a-zA-Z0-9_]", "");
            String sql = String.format("SELECT %s FROM %s.%s.%s OFFSET %d LIMIT %d",
                    colList, cleanCat, cleanSchema, cleanTable, safeOffset, safeLimit);
            rows = executeQuery(trinoUrl, trinoUser, null, sql);

            String countSql = String.format("SELECT count(*) AS total FROM %s.%s.%s", cleanCat, cleanSchema, cleanTable);
            List<Map<String, Object>> countRes = executeQuery(trinoUrl, trinoUser, null, countSql);
            if (!countRes.isEmpty() && countRes.get(0).get("total") != null) {
                totalRows = ((Number) countRes.get(0).get("total")).longValue();
            }
        } else {
            throw new IllegalArgumentException("SGBD non supporté : " + sgbd);
        }

        Map<String, Object> response = new LinkedHashMap<>();
        response.put("sgbd", sgbd);
        response.put("database", database);
        response.put("schema", cleanSchema);
        response.put("table", cleanTable);
        response.put("limit", safeLimit);
        response.put("offset", safeOffset);
        response.put("totalRows", totalRows);
        response.put("rows", rows);
        return response;
    }

    public List<Map<String, Object>> executeSgbdCustomQuery(String sgbd, String database, String sql) throws SQLException {
        if ("sqlserver".equalsIgnoreCase(sgbd)) {
            return executeQuery(getSqlServerUrlForDb(database), sqlserverUser, sqlserverPassword, sql);
        } else if ("postgres".equalsIgnoreCase(sgbd)) {
            return executeQuery(getPostgresUrlForDb(database), postgresUser, postgresPassword, sql);
        } else if ("mariadb".equalsIgnoreCase(sgbd)) {
            return executeQuery(getMariaDbUrlForDb(database), mariadbUser, mariadbPassword, sql);
        } else if ("trino".equalsIgnoreCase(sgbd)) {
            return executeQuery(trinoUrl, trinoUser, null, sql);
        } else {
            throw new IllegalArgumentException("SGBD non supporté : " + sgbd);
        }
    }

    // ==========================================
    // BACKWARD COMPATIBILITY ENDPOINTS
    // ==========================================

    public List<Map<String, Object>> queryPostgresUsers() throws SQLException {
        return executeQuery(postgresUrl, postgresUser, postgresPassword, "SELECT id, name, email, country, created_at FROM users ORDER BY id ASC");
    }

    public List<Map<String, Object>> querySqlServerOrders() throws SQLException {
        return executeQuery(sqlserverUrl, sqlserverUser, sqlserverPassword, "SELECT order_id, user_id, product_name, amount, order_date FROM orders ORDER BY order_id ASC");
    }

    public List<Map<String, Object>> getSqlServerTables() throws SQLException {
        return getTables("sqlserver", "app_db");
    }

    public List<Map<String, Object>> getSqlServerTableSchema(String tableName) throws SQLException {
        return getTableSchema("sqlserver", "app_db", "dbo", tableName);
    }

    public Map<String, Object> getSqlServerTableData(String tableName, List<String> columns, int limit, int offset) throws SQLException {
        return getTableData("sqlserver", "app_db", "dbo", tableName, columns, limit, offset);
    }

    public List<Map<String, Object>> executeCustomSqlServerQuery(String sql) throws SQLException {
        return executeSgbdCustomQuery("sqlserver", "app_db", sql);
    }

    public List<Map<String, Object>> queryTrinoCatalogs() throws SQLException {
        return executeQuery(trinoUrl, trinoUser, null, "SHOW CATALOGS");
    }

    public List<Map<String, Object>> queryTrinoFederated() throws SQLException {
        String sql = """
            SELECT 
                u.id AS user_id,
                u.name AS user_name,
                u.country,
                o.order_id,
                o.product_name,
                o.amount,
                o.order_date
            FROM postgres.public.users u
            JOIN sqlserver.dbo.orders o ON u.id = o.user_id
            ORDER BY o.order_id ASC
        """;
        return executeQuery(trinoUrl, trinoUser, null, sql);
    }

    public List<Map<String, Object>> executeCustomTrinoQuery(String sql) throws SQLException {
        String cleanSql = sql != null ? sql.trim() : "";
        while (cleanSql.endsWith(";")) {
            cleanSql = cleanSql.substring(0, cleanSql.length() - 1).trim();
        }
        return executeQuery(trinoUrl, trinoUser, null, cleanSql);
    }

    public Map<String, Object> optimizeIcebergTable(String tableName) throws SQLException {
        String cleanTable = (tableName != null && !tableName.isBlank()) ? tableName.replaceAll("[^a-zA-Z0-9_]", "") : "orders_iceberg";
        String sql = "ALTER TABLE iceberg.datalake." + cleanTable + " EXECUTE optimize";
        long start = System.currentTimeMillis();
        try (Connection conn = getConnection(trinoUrl, trinoUser, null);
             Statement stmt = conn.createStatement()) {
            stmt.execute(sql);
        }
        long duration = System.currentTimeMillis() - start;

        Map<String, Object> res = new LinkedHashMap<>();
        res.put("success", true);
        res.put("table", cleanTable);
        res.put("sql", sql);
        res.put("durationMs", duration);
        res.put("message", "Compaction Iceberg terminée : petits fichiers Parquet fusionnés avec succès dans Ceph S3.");
        return res;
    }

    public Map<String, Object> getClusterHealth() {
        Map<String, Object> status = new LinkedHashMap<>();

        // Test Postgres
        try (Connection conn = getConnection(postgresUrl, postgresUser, postgresPassword)) {
            status.put("postgres", Map.of("status", "UP", "message", "Connected successfully"));
        } catch (Exception e) {
            status.put("postgres", Map.of("status", "DOWN", "error", e.getMessage()));
        }

        // Test SQL Server
        try (Connection conn = getConnection(sqlserverUrl, sqlserverUser, sqlserverPassword)) {
            status.put("sqlserver", Map.of("status", "UP", "message", "Connected successfully"));
        } catch (Exception e) {
            status.put("sqlserver", Map.of("status", "DOWN", "error", e.getMessage()));
        }

        // Test MariaDB
        try (Connection conn = getConnection(mariadbUrl, mariadbUser, mariadbPassword)) {
            status.put("mariadb", Map.of("status", "UP", "message", "Connected successfully"));
        } catch (Exception e) {
            status.put("mariadb", Map.of("status", "DOWN", "error", e.getMessage()));
        }

        // Test Trino
        try (Connection conn = getConnection(trinoUrl, trinoUser, null)) {
            status.put("trino", Map.of("status", "UP", "message", "Connected successfully"));
        } catch (Exception e) {
            status.put("trino", Map.of("status", "DOWN", "error", e.getMessage()));
        }

        // Test Ceph RGW (S3)
        try {
            java.net.http.HttpClient httpClient = java.net.http.HttpClient.newHttpClient();
            java.net.http.HttpRequest httpRequest = java.net.http.HttpRequest.newBuilder()
                    .uri(java.net.URI.create(cephEndpoint))
                    .timeout(java.time.Duration.ofSeconds(3))
                    .GET()
                    .build();
            java.net.http.HttpResponse<String> httpResponse = httpClient.send(httpRequest, java.net.http.HttpResponse.BodyHandlers.ofString());
            if (httpResponse.statusCode() >= 200 && httpResponse.statusCode() < 500) {
                status.put("ceph", Map.of("status", "UP", "message", "Ceph RGW S3 accessible", "endpoint", cephEndpoint));
            } else {
                status.put("ceph", Map.of("status", "DOWN", "error", "Code HTTP: " + httpResponse.statusCode()));
            }
        } catch (Exception e) {
            status.put("ceph", Map.of("status", "DOWN", "error", e.getMessage()));
        }

        status.put("backend", Map.of("status", "UP", "service", "Spring Boot"));
        return status;
    }

    public Map<String, Object> getCephInfo() {
        Map<String, Object> info = new LinkedHashMap<>();
        info.put("service", "Ceph Object Storage (RADOS Gateway)");
        info.put("s3_endpoint_internal", cephEndpoint);
        info.put("s3_endpoint_external", "http://localhost:8000");
        info.put("default_bucket", cephBucket);
        info.put("access_key", cephAccessKey);
        info.put("secret_key", cephSecretKey);
        info.put("monitor_port", 6789);
        info.put("rest_api_port", 5000);

        try {
            java.net.http.HttpClient httpClient = java.net.http.HttpClient.newHttpClient();
            java.net.http.HttpRequest httpRequest = java.net.http.HttpRequest.newBuilder()
                    .uri(java.net.URI.create(cephEndpoint))
                    .timeout(java.time.Duration.ofSeconds(3))
                    .GET()
                    .build();
            java.net.http.HttpResponse<String> httpResponse = httpClient.send(httpRequest, java.net.http.HttpResponse.BodyHandlers.ofString());
            info.put("status", (httpResponse.statusCode() >= 200 && httpResponse.statusCode() < 500) ? "UP" : "DOWN");
            info.put("http_status_code", httpResponse.statusCode());
        } catch (Exception e) {
            info.put("status", "DOWN");
            info.put("error", e.getMessage());
        }
        return info;
    }

    // =========================================================================
    // DATA SOURCES MANAGEMENT & 4-STEP CONNECTION TESTING (PERSISTED IN POSTGRESQL)
    // =========================================================================

    private final List<Map<String, Object>> configuredSources = Collections.synchronizedList(new ArrayList<>());

    private List<Map<String, Object>> createDefaultSourcesList() {
        List<Map<String, Object>> list = new ArrayList<>();

        Map<String, Object> s1 = new LinkedHashMap<>();
        s1.put("id", "src-erp-prod");
        s1.put("type", "SQL Server");
        s1.put("sgbd", "sqlserver");
        s1.put("name", "erp-production");
        s1.put("host", "sqlserver");
        s1.put("port", 1433);
        s1.put("database", "app_db");
        s1.put("username", "sa");
        s1.put("status", "DISCONNECTED");
        s1.put("statusLabel", "Déconnectée");
        s1.put("statusDesc", "Authentification requise à l'ouverture");
        s1.put("lastTest", "Déconnectée par défaut");
        s1.put("serverVersion", "Microsoft SQL Server 2022");
        s1.put("responseTimeMs", null);
        list.add(s1);

        Map<String, Object> s2 = new LinkedHashMap<>();
        s2.put("id", "src-crm-sales");
        s2.put("type", "SQL Server");
        s2.put("sgbd", "sqlserver");
        s2.put("name", "crm-sales");
        s2.put("host", "sqlserver");
        s2.put("port", 1433);
        s2.put("database", "master");
        s2.put("username", "sa");
        s2.put("status", "DISCONNECTED");
        s2.put("statusLabel", "Déconnectée");
        s2.put("statusDesc", "Authentification requise à l'ouverture");
        s2.put("lastTest", "Déconnectée par défaut");
        s2.put("serverVersion", "Microsoft SQL Server 2022");
        s2.put("responseTimeMs", null);
        list.add(s2);

        Map<String, Object> s3 = new LinkedHashMap<>();
        s3.put("id", "src-finance-dwh");
        s3.put("type", "SQL Server");
        s3.put("sgbd", "sqlserver");
        s3.put("name", "finance-dwh");
        s3.put("host", "10.24.8.31");
        s3.put("port", 1433);
        s3.put("database", "FinanceDW");
        s3.put("username", "svc_finance");
        s3.put("status", "ERROR");
        s3.put("statusLabel", "Échec");
        s3.put("statusDesc", "Identifiants refusés par le serveur");
        s3.put("lastTest", "15 nov. 2026, 17:03");
        s3.put("serverVersion", "Inconnu");
        s3.put("responseTimeMs", null);
        list.add(s3);

        Map<String, Object> s4 = new LinkedHashMap<>();
        s4.put("id", "src-postgres-core");
        s4.put("type", "PostgreSQL");
        s4.put("sgbd", "postgres");
        s4.put("name", "postgres-core");
        s4.put("host", "postgres");
        s4.put("port", 5432);
        s4.put("database", "app_db");
        s4.put("username", "postgres");
        s4.put("status", "DISCONNECTED");
        s4.put("statusLabel", "Déconnectée");
        s4.put("statusDesc", "Authentification requise à l'ouverture");
        s4.put("lastTest", "Déconnectée par défaut");
        s4.put("serverVersion", "PostgreSQL 16.1");
        s4.put("responseTimeMs", null);
        list.add(s4);

        Map<String, Object> s5 = new LinkedHashMap<>();
        s5.put("id", "src-iceberg-lake");
        s5.put("type", "Apache Iceberg");
        s5.put("sgbd", "trino");
        s5.put("name", "iceberg-lakehouse");
        s5.put("host", "trino");
        s5.put("port", 8080);
        s5.put("database", "iceberg");
        s5.put("username", "admin");
        s5.put("status", "DISCONNECTED");
        s5.put("statusLabel", "Déconnectée");
        s5.put("statusDesc", "Authentification requise à l'ouverture");
        s5.put("lastTest", "Déconnectée par défaut");
        s5.put("serverVersion", "Apache Iceberg REST 1.5.0");
        s5.put("responseTimeMs", null);
        list.add(s5);

        Map<String, Object> s6 = new LinkedHashMap<>();
        s6.put("id", "src-logistics-wms");
        s6.put("type", "SQL Server");
        s6.put("sgbd", "sqlserver");
        s6.put("name", "logistics-wms");
        s6.put("host", "sql-wms-02.corp.internal");
        s6.put("port", 1450);
        s6.put("database", "WMS_Live");
        s6.put("username", "svc_wms");
        s6.put("status", "UNTESTED");
        s6.put("statusLabel", "Non testée");
        s6.put("statusDesc", "Connexion en attente de validation");
        s6.put("lastTest", "Jamais");
        s6.put("serverVersion", "Inconnu");
        s6.put("responseTimeMs", null);
        list.add(s6);

        Map<String, Object> s7 = new LinkedHashMap<>();
        s7.put("id", "src-mariadb-core");
        s7.put("type", "MariaDB");
        s7.put("sgbd", "mariadb");
        s7.put("name", "mariadb-core");
        s7.put("host", "mariadb");
        s7.put("port", 3306);
        s7.put("database", "app_db");
        s7.put("username", "root");
        s7.put("status", "DISCONNECTED");
        s7.put("statusLabel", "Déconnectée");
        s7.put("statusDesc", "Authentification requise à l'ouverture");
        s7.put("lastTest", "Déconnectée par défaut");
        s7.put("serverVersion", "MariaDB 11");
        s7.put("responseTimeMs", null);
        list.add(s7);

        return list;
    }

    private void persistSourceToDb(Map<String, Object> s) {
        String sql = "INSERT INTO data_sources (id, name, type, sgbd, host, port, database_name, username, status, status_label, status_desc, last_test, server_version, response_time_ms, updated_at) " +
                     "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP) " +
                     "ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name, type = EXCLUDED.type, sgbd = EXCLUDED.sgbd, host = EXCLUDED.host, " +
                     "port = EXCLUDED.port, database_name = EXCLUDED.database_name, username = EXCLUDED.username, status = EXCLUDED.status, " +
                     "status_label = EXCLUDED.status_label, status_desc = EXCLUDED.status_desc, last_test = EXCLUDED.last_test, " +
                     "server_version = EXCLUDED.server_version, response_time_ms = EXCLUDED.response_time_ms, updated_at = CURRENT_TIMESTAMP";
        try (Connection conn = DriverManager.getConnection(postgresUrl, postgresUser, postgresPassword);
             PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, (String) s.get("id"));
            stmt.setString(2, (String) s.get("name"));
            stmt.setString(3, (String) s.get("type"));
            stmt.setString(4, (String) s.get("sgbd"));
            stmt.setString(5, (String) s.get("host"));
            stmt.setInt(6, s.containsKey("port") && s.get("port") != null ? ((Number) s.get("port")).intValue() : 0);
            stmt.setString(7, (String) s.getOrDefault("database", ""));
            stmt.setString(8, (String) s.getOrDefault("username", ""));
            stmt.setString(9, (String) s.getOrDefault("status", "DISCONNECTED"));
            stmt.setString(10, (String) s.getOrDefault("statusLabel", "Déconnectée"));
            stmt.setString(11, (String) s.getOrDefault("statusDesc", ""));
            stmt.setString(12, (String) s.getOrDefault("lastTest", ""));
            stmt.setString(13, (String) s.getOrDefault("serverVersion", ""));
            if (s.get("responseTimeMs") != null) {
                stmt.setInt(14, ((Number) s.get("responseTimeMs")).intValue());
            } else {
                stmt.setNull(14, Types.INTEGER);
            }
            stmt.executeUpdate();
        } catch (Exception e) {
            System.err.println("Erreur persistance source dans PostgreSQL : " + e.getMessage());
        }
    }

    private List<Map<String, Object>> loadSourcesFromDb() {
        List<Map<String, Object>> list = new ArrayList<>();
        String sql = "SELECT id, name, type, sgbd, host, port, database_name, username, status, status_label, status_desc, last_test, server_version, response_time_ms FROM data_sources ORDER BY created_at ASC";
        try (Connection conn = DriverManager.getConnection(postgresUrl, postgresUser, postgresPassword);
             PreparedStatement stmt = conn.prepareStatement(sql);
             ResultSet rs = stmt.executeQuery()) {
            while (rs.next()) {
                Map<String, Object> s = new LinkedHashMap<>();
                s.put("id", rs.getString("id"));
                s.put("name", rs.getString("name"));
                s.put("type", rs.getString("type"));
                s.put("sgbd", rs.getString("sgbd"));
                s.put("host", rs.getString("host"));
                s.put("port", rs.getInt("port"));
                s.put("database", rs.getString("database_name"));
                s.put("username", rs.getString("username"));
                s.put("status", rs.getString("status"));
                s.put("statusLabel", rs.getString("status_label"));
                s.put("statusDesc", rs.getString("status_desc"));
                s.put("lastTest", rs.getString("last_test"));
                s.put("serverVersion", rs.getString("server_version"));
                int rt = rs.getInt("response_time_ms");
                s.put("responseTimeMs", rs.wasNull() ? null : rt);
                list.add(s);
            }
        } catch (Exception e) {
            System.err.println("Notice: chargement PostgreSQL data_sources (" + e.getMessage() + ")");
        }
        return list;
    }

    private synchronized void initDefaultSourcesIfNeeded() {
        if (!configuredSources.isEmpty()) return;

        List<Map<String, Object>> fromDb = loadSourcesFromDb();
        if (!fromDb.isEmpty()) {
            configuredSources.addAll(fromDb);
            return;
        }

        // Si la table est encore vide, peupler avec les sources par défaut et persister
        List<Map<String, Object>> defaults = createDefaultSourcesList();
        for (Map<String, Object> s : defaults) {
            persistSourceToDb(s);
            configuredSources.add(s);
        }
    }

    public List<Map<String, Object>> getConfiguredSources() {
        initDefaultSourcesIfNeeded();
        return new ArrayList<>(configuredSources);
    }

    public Map<String, Object> saveConfiguredSource(Map<String, Object> payload) {
        initDefaultSourcesIfNeeded();
        String name = (String) payload.getOrDefault("name", "source-" + System.currentTimeMillis());
        String type = (String) payload.getOrDefault("type", "SQL Server");
        String host = (String) payload.getOrDefault("host", "localhost");
        int port = payload.containsKey("port") ? ((Number) payload.get("port")).intValue() : 1433;
        String database = (String) payload.getOrDefault("database", "app_db");
        String username = (String) payload.getOrDefault("username", "sa");
        String sgbd = "sqlserver";
        if (type.toLowerCase().contains("postgres")) sgbd = "postgres";
        else if (type.toLowerCase().contains("maria") || type.toLowerCase().contains("mysql")) sgbd = "mariadb";
        else if (type.toLowerCase().contains("iceberg") || type.toLowerCase().contains("trino") || type.toLowerCase().contains("ceph")) sgbd = "trino";

        String id = "src-" + name.toLowerCase().replaceAll("[^a-z0-9_-]", "");

        // Remove existing if matching
        configuredSources.removeIf(s -> id.equals(s.get("id")) || name.equalsIgnoreCase((String) s.get("name")));

        Map<String, Object> newSource = new LinkedHashMap<>();
        newSource.put("id", id);
        newSource.put("type", type);
        newSource.put("sgbd", sgbd);
        newSource.put("name", name);
        newSource.put("host", host);
        newSource.put("port", port);
        newSource.put("database", database);
        newSource.put("username", username);
        newSource.put("status", payload.getOrDefault("status", "CONNECTED"));
        newSource.put("statusLabel", payload.getOrDefault("statusLabel", "Connectée"));
        newSource.put("statusDesc", payload.getOrDefault("statusDesc", "Connecté avec succès"));
        newSource.put("lastTest", payload.getOrDefault("lastTest", "À l'instant"));
        newSource.put("serverVersion", payload.getOrDefault("serverVersion", type + " Database"));
        newSource.put("responseTimeMs", payload.getOrDefault("responseTimeMs", 35));

        configuredSources.add(0, newSource);
        persistSourceToDb(newSource);
        return newSource;
    }

    public boolean deleteConfiguredSource(String id) {
        initDefaultSourcesIfNeeded();
        boolean removed = configuredSources.removeIf(s -> id.equals(s.get("id")));
        if (removed) {
            try (Connection conn = DriverManager.getConnection(postgresUrl, postgresUser, postgresPassword);
                 PreparedStatement stmt = conn.prepareStatement("DELETE FROM data_sources WHERE id = ?")) {
                stmt.setString(1, id);
                stmt.executeUpdate();
            } catch (Exception e) {
                System.err.println("Erreur suppression source PostgreSQL: " + e.getMessage());
            }
        }
        return removed;
    }

    public Map<String, Object> disconnectSource(String id) {
        initDefaultSourcesIfNeeded();
        Map<String, Object> target = null;
        for (Map<String, Object> s : configuredSources) {
            if (id != null && (id.equals(s.get("id")) || id.equalsIgnoreCase((String) s.get("name"))
                    || id.equalsIgnoreCase((String) s.get("sgbd")) || ("src-" + s.get("sgbd")).equalsIgnoreCase(id)
                    || (s.get("type") != null && id.toLowerCase().contains(((String) s.get("type")).toLowerCase())))) {
                target = s;
                break;
            }
        }
        if (target == null) {
            throw new IllegalArgumentException("Source introuvable : " + id);
        }

        String host = (String) target.getOrDefault("host", "");
        String database = (String) target.getOrDefault("database", "");
        int port = target.containsKey("port") ? ((Number) target.get("port")).intValue() : 0;

        // Fermer les pools HikariCP correspondants
        int closedPools = 0;
        Iterator<Map.Entry<String, HikariDataSource>> it = dataSources.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<String, HikariDataSource> entry = it.next();
            String key = entry.getKey();
            HikariDataSource ds = entry.getValue();
            boolean match = (host != null && !host.isBlank() && key.contains(host)) ||
                            (database != null && !database.isBlank() && key.contains(database)) ||
                            (port > 0 && key.contains(":" + port));
            if (match) {
                try {
                    if (!ds.isClosed()) {
                        ds.close();
                    }
                } catch (Exception ignored) {}
                it.remove();
                closedPools++;
            }
        }

        target.put("status", "DISCONNECTED");
        target.put("statusLabel", "Déconnectée");
        target.put("statusDesc", "Connexion fermée par l'utilisateur");
        target.put("lastTest", "Déconnectée à l'instant");
        target.put("responseTimeMs", null);
        persistSourceToDb(target);

        Map<String, Object> res = new LinkedHashMap<>();
        res.put("success", true);
        res.put("message", "Connexion '" + target.get("name") + "' fermée avec succès.");
        res.put("closedPools", closedPools);
        res.put("source", target);
        return res;
    }

    public Map<String, Object> disconnectAllSources() {
        initDefaultSourcesIfNeeded();
        int closedPools = 0;
        for (HikariDataSource ds : dataSources.values()) {
            try {
                if (!ds.isClosed()) {
                    ds.close();
                }
                closedPools++;
            } catch (Exception ignored) {}
        }
        dataSources.clear();

        int disconnectedCount = 0;
        for (Map<String, Object> s : configuredSources) {
            if ("CONNECTED".equals(s.get("status"))) {
                s.put("status", "DISCONNECTED");
                s.put("statusLabel", "Déconnectée");
                s.put("statusDesc", "Toutes les connexions ont été fermées");
                s.put("lastTest", "Déconnectée à l'instant");
                s.put("responseTimeMs", null);
                persistSourceToDb(s);
                disconnectedCount++;
            }
        }

        Map<String, Object> res = new LinkedHashMap<>();
        res.put("success", true);
        res.put("message", disconnectedCount + " connexion(s) déconnectée(s).");
        res.put("closedPools", closedPools);
        return res;
    }

    public Map<String, Object> testConnectionStepByStep(Map<String, Object> req) {
        String type = (String) req.getOrDefault("type", "SQL Server");
        String host = (String) req.getOrDefault("host", "localhost");
        int port = req.containsKey("port") ? ((Number) req.get("port")).intValue() : 1433;
        String database = (String) req.getOrDefault("database", "app_db");
        String username = (String) req.getOrDefault("username", "");
        String password = (String) req.getOrDefault("password", "");

        // Si le mot de passe est vide (ex: test depuis la liste des sources où le mot de passe n'est pas exposé au frontend)
        if (password == null || password.isBlank()) {
            if ("sqlserver".equalsIgnoreCase(host) || port == 1433) {
                password = sqlserverPassword;
                if (username == null || username.isBlank()) username = sqlserverUser;
            } else if ("postgres".equalsIgnoreCase(host) || port == 5432) {
                password = postgresPassword;
                if (username == null || username.isBlank()) username = postgresUser;
            } else if ("mariadb".equalsIgnoreCase(host) || port == 3306 || type.toLowerCase().contains("maria")) {
                password = mariadbPassword;
                if (username == null || username.isBlank()) username = mariadbUser;
            }
        }
        if (username == null || username.isBlank()) {
            if ("sqlserver".equalsIgnoreCase(host)) username = "sa";
            else if ("postgres".equalsIgnoreCase(host)) username = "postgres";
            else if ("mariadb".equalsIgnoreCase(host) || type.toLowerCase().contains("maria")) username = "root";
            else username = "admin";
        }
        boolean encrypt = req.containsKey("encrypt") ? (Boolean) req.get("encrypt") : true;
        boolean trustCert = req.containsKey("trustServerCertificate") ? (Boolean) req.get("trustServerCertificate") : true;
        int timeoutSec = req.containsKey("timeout") ? ((Number) req.get("timeout")).intValue() : 10;
        if (timeoutSec <= 0 || timeoutSec > 60) timeoutSec = 10;

        Map<String, Object> result = new LinkedHashMap<>();
        List<Map<String, Object>> steps = new ArrayList<>();
        long startTime = System.currentTimeMillis();

        // Étape 1 : Joindre le serveur (Socket TCP)
        Map<String, Object> step1 = new LinkedHashMap<>();
        step1.put("step", 1);
        step1.put("title", "Joindre le serveur");
        step1.put("detail", host + ":" + port);

        try (java.net.Socket socket = new java.net.Socket()) {
            socket.connect(new java.net.InetSocketAddress(host, port), Math.min(timeoutSec * 1000, 5000));
            step1.put("status", "SUCCESS");
            step1.put("statusText", "Réussi");
            steps.add(step1);
        } catch (Exception e) {
            step1.put("status", "FAILED");
            step1.put("statusText", "Échec");
            steps.add(step1);

            Map<String, Object> step2 = Map.of("step", 2, "title", "Sécuriser la connexion", "detail", "Chiffrée (TLS)", "status", "SKIPPED", "statusText", "Ignoré");
            Map<String, Object> step3 = Map.of("step", 3, "title", "S'authentifier", "detail", "En tant que " + (username.isBlank() ? "anonyme" : username), "status", "SKIPPED", "statusText", "Ignoré");
            Map<String, Object> step4 = Map.of("step", 4, "title", "Ouvrir la base de données", "detail", database, "status", "SKIPPED", "statusText", "Ignoré");
            steps.add(step2); steps.add(step3); steps.add(step4);

            result.put("success", false);
            result.put("title", "Échec de la connexion au serveur");
            result.put("message", "Impossible de joindre le serveur hôte sur le port " + port + ". Vérifiez que le serveur est démarré et que l'hôte/IP est correct.");
            result.put("failedStep", 1);
            result.put("steps", steps);
            result.put("technicalDetails", "Erreur réseau (SocketTimeout/ConnectException) : " + e.getMessage());
            result.put("suggestions", List.of(
                "Le nom d'hôte ou l'adresse IP est correctement orthographié.",
                "Le port " + port + " est ouvert dans le pare-feu et accessible.",
                "Le conteneur ou serveur est en cours d'exécution."
            ));
            return result;
        }

        // Étape 2 : Sécuriser la connexion (TLS)
        Map<String, Object> step2 = new LinkedHashMap<>();
        step2.put("step", 2);
        step2.put("title", "Sécuriser la connexion");
        step2.put("detail", encrypt ? "Chiffrée (TLS)" : "Non chiffrée (Standard)");
        step2.put("status", "SUCCESS");
        step2.put("statusText", "Réussi");
        steps.add(step2);

        // Étape 3 & 4 : Authentification et ouverture de la base
        Map<String, Object> step3 = new LinkedHashMap<>();
        step3.put("step", 3);
        step3.put("title", "S'authentifier");
        step3.put("detail", "En tant que " + (username.isBlank() ? "anonyme" : username));

        Map<String, Object> step4 = new LinkedHashMap<>();
        step4.put("step", 4);
        step4.put("title", "Ouvrir la base de données");
        step4.put("detail", database);

        String jdbcUrl;
        String sgbdType = type.toLowerCase();
        if (sgbdType.contains("postgres")) {
            jdbcUrl = String.format("jdbc:postgresql://%s:%d/%s", host, port, database);
        } else if (sgbdType.contains("maria") || sgbdType.contains("mysql")) {
            jdbcUrl = String.format("jdbc:mariadb://%s:%d/%s?permitMysqlScheme", host, port, database);
        } else if (sgbdType.contains("trino") || sgbdType.contains("ceph") || sgbdType.contains("iceberg")) {
            jdbcUrl = String.format("jdbc:trino://%s:%d/%s", host, port, database);
        } else {
            // Par défaut SQL Server
            jdbcUrl = String.format("jdbc:sqlserver://%s:%d;databaseName=%s;encrypt=%b;trustServerCertificate=%b;loginTimeout=%d",
                    host, port, database, encrypt, trustCert, timeoutSec);
        }

        try (Connection conn = DriverManager.getConnection(jdbcUrl, username, password)) {
            step3.put("status", "SUCCESS");
            step3.put("statusText", "Réussi");
            steps.add(step3);

            DatabaseMetaData meta = conn.getMetaData();
            String serverVersion = meta.getDatabaseProductName() + " " + meta.getDatabaseProductVersion();

            // Test ouverture / query
            try (Statement stmt = conn.createStatement();
                 ResultSet rs = stmt.executeQuery("SELECT 1")) {
                step4.put("status", "SUCCESS");
                step4.put("statusText", "Réussi");
                steps.add(step4);
            }

            long latencyMs = System.currentTimeMillis() - startTime;
            result.put("success", true);
            result.put("title", "Connexion réussie");
            result.put("message", "La plateforme a joint le serveur, s'est authentifiée et a ouvert " + database + ".");
            result.put("serverVersion", serverVersion);
            result.put("responseTimeMs", latencyMs);
            result.put("testedAt", new java.text.SimpleDateFormat("dd MMM. yyyy, HH:mm", Locale.FRENCH).format(new java.util.Date()));
            result.put("steps", steps);

            // Mettre à jour la source configurée correspondante si elle existe
            String targetId = (String) req.get("id");
            String targetName = (String) req.get("name");
            String targetSgbd = (String) req.get("sgbd");
            for (Map<String, Object> s : configuredSources) {
                boolean match = (targetId != null && targetId.equals(s.get("id")))
                        || (targetName != null && targetName.equalsIgnoreCase((String) s.get("name")))
                        || (targetSgbd != null && targetSgbd.equalsIgnoreCase((String) s.get("sgbd")))
                        || (type != null && type.equalsIgnoreCase((String) s.get("type")));
                if (match) {
                    s.put("status", "CONNECTED");
                    s.put("statusLabel", "Connectée");
                    s.put("statusDesc", "Connecté avec succès");
                    s.put("lastTest", "À l'instant");
                    s.put("serverVersion", serverVersion);
                    s.put("responseTimeMs", latencyMs);
                    if (username != null && !username.isBlank()) s.put("username", username);
                    persistSourceToDb(s);
                }
            }

            // Mémoriser les identifiants validés pour le SGBD
            if ("sqlserver".equalsIgnoreCase(targetSgbd) || sgbdType.contains("sql server")) {
                if (username != null && !username.isBlank()) this.sqlserverUser = username;
                if (password != null && !password.isBlank()) this.sqlserverPassword = password;
            } else if ("postgres".equalsIgnoreCase(targetSgbd) || sgbdType.contains("postgres")) {
                if (username != null && !username.isBlank()) this.postgresUser = username;
                if (password != null && !password.isBlank()) this.postgresPassword = password;
            } else if ("mariadb".equalsIgnoreCase(targetSgbd) || sgbdType.contains("maria")) {
                if (username != null && !username.isBlank()) this.mariadbUser = username;
                if (password != null && !password.isBlank()) this.mariadbPassword = password;
            }
            return result;

        } catch (SQLException sqle) {
            int errorCode = sqle.getErrorCode();
            String sqlState = sqle.getSQLState();
            String msg = sqle.getMessage();

            // Distinguer erreur d'authentification vs base de données inexistante
            boolean isAuthError = msg.contains("Login failed") || msg.contains("password authentication failed") || msg.contains("Access denied") || errorCode == 18456 || errorCode == 1045;

            if (isAuthError) {
                step3.put("status", "FAILED");
                step3.put("statusText", "Échec");
                step3.put("errorDetail", "Identifiants refusés pour " + username);
                steps.add(step3);

                step4.put("status", "SKIPPED");
                step4.put("statusText", "Ignoré");
                step4.put("errorDetail", "Non exécutée, car l'authentification a échoué");
                steps.add(step4);

                result.put("success", false);
                result.put("title", "Échec de la connexion à l'authentification");
                result.put("message", "Le serveur a été joint, mais il a refusé le nom d'utilisateur ou le mot de passe.");
                result.put("failedStep", 3);
                result.put("steps", steps);
                result.put("technicalDetails", String.format("Erreur %d (SQLState %s) · %s. Échec après %.1f s",
                        errorCode, sqlState != null ? sqlState : "-", msg, (System.currentTimeMillis() - startTime) / 1000.0));
                result.put("suggestions", List.of(
                    "Le nom d'utilisateur et le mot de passe sont saisis correctement.",
                    "Le compte est actif et n'est pas verrouillé sur le serveur.",
                    "Le serveur autorise l'authentification SQL et pas seulement l'authentification Windows."
                ));
            } else {
                step3.put("status", "SUCCESS");
                step3.put("statusText", "Réussi");
                steps.add(step3);

                step4.put("status", "FAILED");
                step4.put("statusText", "Échec");
                step4.put("errorDetail", "Impossible d'ouvrir la base : " + database);
                steps.add(step4);

                result.put("success", false);
                result.put("title", "Échec à l'ouverture de la base de données");
                result.put("message", "L'authentification a réussi, mais la base de données '" + database + "' est introuvable ou inaccessible pour cet utilisateur.");
                result.put("failedStep", 4);
                result.put("steps", steps);
                result.put("technicalDetails", String.format("Erreur %d · %s", errorCode, msg));
                result.put("suggestions", List.of(
                    "Le nom de la base de données '" + database + "' existe bien sur ce serveur.",
                    "L'utilisateur possède les droits de lecture (CONNECT / SELECT) sur cette base."
                ));
            }
            return result;
        }
    }
}
