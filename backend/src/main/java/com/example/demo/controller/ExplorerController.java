package com.example.demo.controller;

import com.example.demo.service.QueryService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.*;

@RestController
@RequestMapping("/api/explorer")
@CrossOrigin(origins = "*")
public class ExplorerController {

    private final QueryService queryService;

    public ExplorerController(QueryService queryService) {
        this.queryService = queryService;
    }

    @GetMapping("/sgbd-list")
    public ResponseEntity<?> getSgbdList() {
        return ResponseEntity.ok(queryService.getSgbdList());
    }

    @GetMapping("/{sgbd}/databases")
    public ResponseEntity<?> getDatabases(@PathVariable("sgbd") String sgbd) {
        try {
            return ResponseEntity.ok(queryService.getDatabases(sgbd));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/{sgbd}/databases/{database}/tables")
    public ResponseEntity<?> getTables(@PathVariable("sgbd") String sgbd, @PathVariable("database") String database) {
        try {
            return ResponseEntity.ok(queryService.getTables(sgbd, database));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/{sgbd}/databases/{database}/tables/{tableName}/schema")
    public ResponseEntity<?> getTableSchema(
            @PathVariable("sgbd") String sgbd,
            @PathVariable("database") String database,
            @PathVariable("tableName") String tableName,
            @RequestParam(value = "schema", required = false) String schema) {
        try {
            return ResponseEntity.ok(queryService.getTableSchema(sgbd, database, schema, tableName));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/{sgbd}/databases/{database}/table-data")
    public ResponseEntity<?> getTableData(
            @PathVariable("sgbd") String sgbd,
            @PathVariable("database") String database,
            @RequestBody Map<String, Object> payload) {
        try {
            String table = (String) payload.get("table");
            if (table == null || table.isBlank()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Le paramètre 'table' est obligatoire"));
            }
            String schema = (String) payload.get("schema");
            @SuppressWarnings("unchecked")
            List<String> columns = (List<String>) payload.get("columns");
            int limit = payload.containsKey("limit") ? ((Number) payload.get("limit")).intValue() : 50;
            int offset = payload.containsKey("offset") ? ((Number) payload.get("offset")).intValue() : 0;
            return ResponseEntity.ok(queryService.getTableData(sgbd, database, schema, table, columns, limit, offset));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/{sgbd}/databases/{database}/query")
    public ResponseEntity<?> runCustomQuery(
            @PathVariable("sgbd") String sgbd,
            @PathVariable("database") String database,
            @RequestBody Map<String, String> payload) {
        String query = payload.get("query");
        if (query == null || query.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("error", "Le paramètre 'query' est obligatoire"));
        }
        try {
            return ResponseEntity.ok(queryService.executeSgbdCustomQuery(sgbd, database, query));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    // =========================================================================
    // DATA SOURCES & CONNECTION TESTING
    // =========================================================================

    @GetMapping("/sources")
    public ResponseEntity<?> getConfiguredSources() {
        return ResponseEntity.ok(queryService.getConfiguredSources());
    }

    @PostMapping("/sources")
    public ResponseEntity<?> saveConfiguredSource(@RequestBody Map<String, Object> payload) {
        try {
            return ResponseEntity.ok(queryService.saveConfiguredSource(payload));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @DeleteMapping("/sources/{id}")
    public ResponseEntity<?> deleteConfiguredSource(@PathVariable("id") String id) {
        boolean deleted = queryService.deleteConfiguredSource(id);
        return ResponseEntity.ok(Map.of("success", deleted));
    }

    @PostMapping("/sources/{id}/disconnect")
    public ResponseEntity<?> disconnectSource(@PathVariable("id") String id) {
        try {
            return ResponseEntity.ok(queryService.disconnectSource(id));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/sources/disconnect-all")
    public ResponseEntity<?> disconnectAllSources() {
        try {
            return ResponseEntity.ok(queryService.disconnectAllSources());
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/sources/test")
    public ResponseEntity<?> testConnection(@RequestBody Map<String, Object> payload) {
        try {
            return ResponseEntity.ok(queryService.testConnectionStepByStep(payload));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage()));
        }
    }
}
