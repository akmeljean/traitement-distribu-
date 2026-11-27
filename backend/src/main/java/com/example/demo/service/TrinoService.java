package com.example.demo.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.sql.SQLException;
import java.util.*;

/**
 * Service dédié aux opérations sur Trino et Apache Iceberg (Moteur de calcul distribué & Lakehouse).
 * Isole les requêtes fédérées, catalogues et la compaction des tables Iceberg.
 */
@Service
public class TrinoService {

    @Value("${app.trino.url:jdbc:trino://trino:8080/}")
    private String trinoUrl;

    @Value("${app.trino.user:admin}")
    private String trinoUser;

    private final QueryService queryService;

    public TrinoService(QueryService queryService) {
        this.queryService = queryService;
    }

    public List<Map<String, Object>> queryCatalogs() throws SQLException {
        return queryService.executeQuery(trinoUrl, trinoUser, null, "SHOW CATALOGS");
    }

    public List<Map<String, Object>> queryFederated() throws SQLException {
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
        return queryService.executeQuery(trinoUrl, trinoUser, null, sql);
    }

    public List<Map<String, Object>> executeCustomQuery(String query) throws SQLException {
        String cleanSql = query != null ? query.trim() : "";
        while (cleanSql.endsWith(";")) {
            cleanSql = cleanSql.substring(0, cleanSql.length() - 1).trim();
        }
        return queryService.executeQuery(trinoUrl, trinoUser, null, cleanSql);
    }

    public Map<String, Object> optimizeIcebergTable(String tableName) throws SQLException {
        return queryService.optimizeIcebergTable(tableName);
    }
}
