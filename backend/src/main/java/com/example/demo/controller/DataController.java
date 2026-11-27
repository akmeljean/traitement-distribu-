package com.example.demo.controller;

import com.example.demo.service.QueryService;
import com.example.demo.service.TrinoService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.*;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "*")
public class DataController {

    private final QueryService queryService;
    private final TrinoService trinoService;

    public DataController(QueryService queryService, TrinoService trinoService) {
        this.queryService = queryService;
        this.trinoService = trinoService;
    }

    @GetMapping("/status")
    public ResponseEntity<Map<String, Object>> getStatus() {
        return ResponseEntity.ok(queryService.getClusterHealth());
    }

    @GetMapping("/ceph/info")
    public ResponseEntity<Map<String, Object>> getCephInfo() {
        return ResponseEntity.ok(queryService.getCephInfo());
    }

    @GetMapping("/postgres/users")
    public ResponseEntity<?> getPostgresUsers() {
        try {
            return ResponseEntity.ok(queryService.queryPostgresUsers());
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/sqlserver/orders")
    public ResponseEntity<?> getSqlServerOrders() {
        try {
            return ResponseEntity.ok(queryService.querySqlServerOrders());
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/sqlserver/tables")
    public ResponseEntity<?> getSqlServerTables() {
        try {
            return ResponseEntity.ok(queryService.getSqlServerTables());
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/sqlserver/tables/{tableName}/schema")
    public ResponseEntity<?> getSqlServerTableSchema(@PathVariable("tableName") String tableName) {
        try {
            return ResponseEntity.ok(queryService.getSqlServerTableSchema(tableName));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/sqlserver/table-data")
    public ResponseEntity<?> getSqlServerTableData(@RequestBody Map<String, Object> payload) {
        try {
            String table = (String) payload.get("table");
            if (table == null || table.isBlank()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Le paramètre 'table' est obligatoire"));
            }
            @SuppressWarnings("unchecked")
            List<String> columns = (List<String>) payload.get("columns");
            int limit = payload.containsKey("limit") ? ((Number) payload.get("limit")).intValue() : 50;
            int offset = payload.containsKey("offset") ? ((Number) payload.get("offset")).intValue() : 0;
            return ResponseEntity.ok(queryService.getSqlServerTableData(table, columns, limit, offset));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/sqlserver/query")
    public ResponseEntity<?> runCustomSqlServerQuery(@RequestBody Map<String, String> payload) {
        String query = payload.get("query");
        if (query == null || query.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("error", "Le paramètre 'query' est obligatoire"));
        }
        try {
            return ResponseEntity.ok(queryService.executeCustomSqlServerQuery(query));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/trino/catalogs")
    public ResponseEntity<?> getTrinoCatalogs() {
        try {
            return ResponseEntity.ok(trinoService.queryCatalogs());
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/trino/cross-query")
    public ResponseEntity<?> getCrossDatabaseData() {
        try {
            return ResponseEntity.ok(trinoService.queryFederated());
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/trino/query")
    public ResponseEntity<?> runCustomQuery(@RequestBody Map<String, String> payload) {
        String query = payload.get("query");
        if (query == null || query.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("error", "Le paramètre 'query' est obligatoire"));
        }
        try {
            return ResponseEntity.ok(trinoService.executeCustomQuery(query));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/iceberg/optimize")
    public ResponseEntity<?> optimizeIceberg(@RequestBody(required = false) Map<String, String> payload) {
        try {
            String table = payload != null ? payload.getOrDefault("table", "orders_iceberg") : "orders_iceberg";
            return ResponseEntity.ok(trinoService.optimizeIcebergTable(table));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", "Erreur lors de la compaction Iceberg: " + e.getMessage()));
        }
    }
}
