package com.example.demo.controller;

import com.example.demo.service.AuthService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.*;

@RestController
@RequestMapping("/api/auth")
@CrossOrigin(origins = "*")
public class AuthController {

    private final AuthService authService;

    public AuthController(AuthService authService) {
        this.authService = authService;
    }

    @PostMapping("/login")
    public ResponseEntity<?> login(@RequestBody Map<String, String> credentials) {
        try {
            String email = credentials.get("email");
            String password = credentials.get("password");

            Map<String, Object> result = authService.authenticate(email, password);
            if (result == null) {
                return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                        .body(Map.of("error", "Email ou mot de passe incorrect."));
            }

            return ResponseEntity.ok(Map.of(
                    "message", "Connexion réussie via PostgreSQL & JWT émis !",
                    "accessToken", result.get("accessToken"),
                    "refreshToken", result.get("refreshToken"),
                    "user", result.get("user")
            ));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(Map.of("error", "Erreur serveur PostgreSQL : " + e.getMessage()));
        }
    }

    @PostMapping("/register")
    public ResponseEntity<?> register(@RequestBody Map<String, String> data) {
        try {
            String name = data.get("name");
            String email = data.get("email");
            String password = data.get("password");
            String country = data.get("country");

            Map<String, Object> result = authService.register(name, email, password, country);

            return ResponseEntity.status(HttpStatus.CREATED).body(Map.of(
                    "message", "Compte créé avec succès dans PostgreSQL & JWT émis !",
                    "accessToken", result.get("accessToken"),
                    "refreshToken", result.get("refreshToken"),
                    "user", result.get("user")
            ));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(Map.of("error", "Erreur lors de l'enregistrement dans PostgreSQL : " + e.getMessage()));
        }
    }

    @PostMapping("/refresh")
    public ResponseEntity<?> refreshToken(@RequestBody Map<String, String> payload) {
        try {
            String refreshToken = payload.get("refreshToken");
            Map<String, Object> result = authService.refreshToken(refreshToken);
            return ResponseEntity.ok(Map.of(
                    "message", "Jeton d'accès renouvelé avec succès via Redis !",
                    "accessToken", result.get("accessToken"),
                    "refreshToken", result.get("refreshToken"),
                    "user", result.get("user")
            ));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED).body(Map.of("error", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(Map.of("error", "Erreur serveur : " + e.getMessage()));
        }
    }

    @PostMapping("/logout")
    public ResponseEntity<?> logout(@RequestHeader(value = "Authorization", required = false) String authHeader) {
        authService.logout(authHeader);
        return ResponseEntity.ok(Map.of("message", "Déconnexion validée. Jeton révoqué dans Redis."));
    }

    @GetMapping("/demo-accounts")
    public ResponseEntity<?> getDemoAccounts() {
        try {
            return ResponseEntity.ok(authService.getDemoAccounts());
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(Map.of("error", e.getMessage()));
        }
    }
}
