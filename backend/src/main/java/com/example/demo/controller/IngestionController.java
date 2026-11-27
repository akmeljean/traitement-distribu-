package com.example.demo.controller;

import com.example.demo.service.RedisAuthService;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

@RestController
@RequestMapping("/api/ingestion")
@CrossOrigin(origins = "*")
public class IngestionController {

    private final HttpClient httpClient;
    private final String ingestionServiceUrl;
    private final RedisAuthService redisAuthService;
    private final com.example.demo.service.QueryService queryService;
    private final ObjectMapper objectMapper = new ObjectMapper();

    @Autowired
    public IngestionController(
            @Value("${ingestion.service.url:http://host.docker.internal:5005}") String ingestionServiceUrl,
            RedisAuthService redisAuthService,
            @Autowired(required = false) com.example.demo.service.QueryService queryService) {
        this.ingestionServiceUrl = ingestionServiceUrl;
        this.redisAuthService = redisAuthService;
        this.queryService = queryService;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(10))
                .build();
    }

    @GetMapping("/status")
    public ResponseEntity<String> getStatus() {
        return forwardGet("/api/ingestion/status");
    }

    @GetMapping("/history")
    public ResponseEntity<String> getHistory() {
        return forwardGet("/api/ingestion/history");
    }

    @GetMapping("/s3-files")
    public ResponseEntity<String> getS3Files(
            @RequestParam(value = "prefix", defaultValue = "datalake/") String prefix,
            @RequestParam(value = "bucket", defaultValue = "storage-bucket") String bucket) {
        String path = String.format("/api/ingestion/s3-files?prefix=%s&bucket=%s",
                java.net.URLEncoder.encode(prefix, java.nio.charset.StandardCharsets.UTF_8),
                java.net.URLEncoder.encode(bucket, java.nio.charset.StandardCharsets.UTF_8));
        return forwardGet(path);
    }

    @GetMapping("/preview-parquet")
    public ResponseEntity<String> previewParquet(
            @RequestParam("key") String key,
            @RequestParam(value = "bucket", defaultValue = "storage-bucket") String bucket) {
        String path = String.format("/api/ingestion/preview-parquet?key=%s&bucket=%s",
                java.net.URLEncoder.encode(key, java.nio.charset.StandardCharsets.UTF_8),
                java.net.URLEncoder.encode(bucket, java.nio.charset.StandardCharsets.UTF_8));
        return forwardGet(path);
    }

    @PostMapping("/extract")
    public ResponseEntity<String> triggerExtraction(@RequestBody String requestBody) {
        String tableName = "default_table";
        String sgbd = "sqlserver";
        try {
            JsonNode node = objectMapper.readTree(requestBody);
            if (node.has("table")) {
                tableName = node.get("table").asText();
            } else if (node.has("table_name")) {
                tableName = node.get("table_name").asText();
            } else if (node.has("tableName")) {
                tableName = node.get("tableName").asText();
            }
            if (node.has("sgbd")) {
                sgbd = node.get("sgbd").asText();
            }
        } catch (Exception ignored) {}

        // Sécurité : Vérifier que le SGBD source est connecté
        if (queryService != null && queryService.isSgbdDisconnected(sgbd)) {
            return ResponseEntity.status(HttpStatus.BAD_REQUEST)
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(String.format("{\"error\": \"Extraction impossible : le SGBD '%s' est actuellement déconnecté. Veuillez vous authentifier auprès de ce système avant de lancer l'ingestion.\"}", sgbd));
        }

        // Verrou distribué Redis anti-conflit d'écriture
        String lockOwner = "job_" + System.currentTimeMillis();
        boolean lockAcquired = redisAuthService.acquireLock(tableName, lockOwner, 300); // TTL 5 min
        if (!lockAcquired) {
            String currentOwner = redisAuthService.getLockOwner(tableName);
            return ResponseEntity.status(HttpStatus.CONFLICT)
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(String.format("{\"error\": \"Conflit d'écriture : un job d'ingestion est déjà en cours d'exécution sur la table '%s' (verrou: %s). Veuillez patienter que le job actif se termine.\"}", tableName, currentOwner));
        }

        try {
            HttpRequest request = HttpRequest.newBuilder()
                    .uri(URI.create(ingestionServiceUrl + "/api/ingestion/extract"))
                    .timeout(Duration.ofMinutes(15))
                    .header("Content-Type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(requestBody))
                    .build();

            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            return ResponseEntity.status(response.statusCode())
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(response.body());
        } catch (Exception e) {
            return ResponseEntity.status(500)
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(String.format("{\"error\": \"Erreur lors de l'appel au service d'ingestion: %s\"}", e.getMessage()));
        } finally {
            redisAuthService.releaseLock(tableName, lockOwner);
        }
    }

    private ResponseEntity<String> forwardGet(String subPath) {
        try {
            HttpRequest request = HttpRequest.newBuilder()
                    .uri(URI.create(ingestionServiceUrl + subPath))
                    .timeout(Duration.ofSeconds(30))
                    .GET()
                    .build();

            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            return ResponseEntity.status(response.statusCode())
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(response.body());
        } catch (Exception e) {
            return ResponseEntity.status(500)
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(String.format("{\"error\": \"Impossible de joindre le service d'ingestion (%s): %s\"}", ingestionServiceUrl, e.getMessage()));
        }
    }
}
