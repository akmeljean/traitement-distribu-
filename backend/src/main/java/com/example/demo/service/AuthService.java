package com.example.demo.service;

import com.example.demo.security.JwtService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.sql.*;
import java.util.*;

@Service
public class AuthService {

    @Value("${app.postgres.url:jdbc:postgresql://postgres:5432/app_db}")
    private String postgresUrl;

    @Value("${app.postgres.user:postgres}")
    private String postgresUser;

    @Value("${app.postgres.password:postgres_password}")
    private String postgresPassword;

    private final JwtService jwtService;
    private final RedisAuthService redisAuthService;
    private final PasswordEncoder passwordEncoder;

    @Autowired
    public AuthService(JwtService jwtService, RedisAuthService redisAuthService, PasswordEncoder passwordEncoder) {
        this.jwtService = jwtService;
        this.redisAuthService = redisAuthService;
        this.passwordEncoder = passwordEncoder;
    }

    public Map<String, Object> authenticate(String email, String password) throws SQLException {
        if (email == null || password == null || email.isBlank() || password.isBlank()) {
            throw new IllegalArgumentException("L'email et le mot de passe sont obligatoires.");
        }

        String sql = "SELECT id, name, email, country, password, created_at FROM users WHERE LOWER(email) = LOWER(?)";

        try (Connection conn = DriverManager.getConnection(postgresUrl, postgresUser, postgresPassword);
             PreparedStatement stmt = conn.prepareStatement(sql)) {

            stmt.setString(1, email.trim());

            try (ResultSet rs = stmt.executeQuery()) {
                if (rs.next()) {
                    String storedPassword = rs.getString("password");
                    boolean passwordMatches = false;

                    if (storedPassword != null) {
                        // Supporte à la fois BCrypt et le mot de passe en clair hérité
                        if (storedPassword.startsWith("$2a$") || storedPassword.startsWith("$2b$") || storedPassword.startsWith("$2y$")) {
                            passwordMatches = passwordEncoder.matches(password.trim(), storedPassword);
                        } else {
                            passwordMatches = storedPassword.equals(password.trim());
                        }
                    }

                    if (passwordMatches) {
                        int userId = rs.getInt("id");
                        String name = rs.getString("name");
                        String userEmail = rs.getString("email");
                        String country = rs.getString("country");
                        Timestamp createdAt = rs.getTimestamp("created_at");

                        // 1. Génération de l'Access Token (15 min) et Refresh Token (7 jours)
                        String accessToken = jwtService.generateAccessToken(String.valueOf(userId), userEmail, name, "DATA_ENGINEER");
                        String refreshToken = jwtService.generateRefreshToken(String.valueOf(userId));

                        // 2. Enregistrement du Refresh Token dans Redis
                        redisAuthService.saveRefreshToken(String.valueOf(userId), refreshToken, jwtService.getRefreshTokenExpirationMs());

                        Map<String, Object> user = new LinkedHashMap<>();
                        user.put("id", userId);
                        user.put("name", name);
                        user.put("email", userEmail);
                        user.put("country", country);
                        user.put("created_at", createdAt);
                        user.put("role", "DATA_ENGINEER");
                        user.put("token", accessToken);
                        user.put("accessToken", accessToken);
                        user.put("refreshToken", refreshToken);

                        Map<String, Object> response = new LinkedHashMap<>();
                        response.put("accessToken", accessToken);
                        response.put("refreshToken", refreshToken);
                        response.put("user", user);
                        return response;
                    }
                }
            }
        }
        return null;
    }

    public Map<String, Object> register(String name, String email, String password, String country) throws SQLException {
        if (name == null || email == null || password == null || name.isBlank() || email.isBlank() || password.isBlank()) {
            throw new IllegalArgumentException("Le nom, l'email et le mot de passe sont obligatoires.");
        }

        String checkSql = "SELECT COUNT(*) FROM users WHERE LOWER(email) = LOWER(?)";
        String insertSql = "INSERT INTO users (name, email, password, country) VALUES (?, ?, ?, ?) RETURNING id, name, email, country, created_at";

        try (Connection conn = DriverManager.getConnection(postgresUrl, postgresUser, postgresPassword)) {
            try (PreparedStatement checkStmt = conn.prepareStatement(checkSql)) {
                checkStmt.setString(1, email.trim());
                try (ResultSet rs = checkStmt.executeQuery()) {
                    if (rs.next() && rs.getInt(1) > 0) {
                        throw new IllegalArgumentException("Un compte existe déjà avec cette adresse email.");
                    }
                }
            }

            try (PreparedStatement insertStmt = conn.prepareStatement(insertSql)) {
                insertStmt.setString(1, name.trim());
                insertStmt.setString(2, email.trim());
                // Hashage BCrypt sécurisé en production
                insertStmt.setString(3, passwordEncoder.encode(password.trim()));
                insertStmt.setString(4, (country != null && !country.isBlank()) ? country.trim() : "France");

                try (ResultSet rs = insertStmt.executeQuery()) {
                    if (rs.next()) {
                        int userId = rs.getInt("id");
                        String userEmail = rs.getString("email");
                        String userName = rs.getString("name");

                        String accessToken = jwtService.generateAccessToken(String.valueOf(userId), userEmail, userName, "DATA_ENGINEER");
                        String refreshToken = jwtService.generateRefreshToken(String.valueOf(userId));

                        redisAuthService.saveRefreshToken(String.valueOf(userId), refreshToken, jwtService.getRefreshTokenExpirationMs());

                        Map<String, Object> user = new LinkedHashMap<>();
                        user.put("id", userId);
                        user.put("name", userName);
                        user.put("email", userEmail);
                        user.put("country", rs.getString("country"));
                        user.put("created_at", rs.getTimestamp("created_at"));
                        user.put("token", accessToken);
                        user.put("accessToken", accessToken);
                        user.put("refreshToken", refreshToken);

                        Map<String, Object> response = new LinkedHashMap<>();
                        response.put("accessToken", accessToken);
                        response.put("refreshToken", refreshToken);
                        response.put("user", user);
                        return response;
                    }
                }
            }
        }
        throw new SQLException("Échec de la création du compte.");
    }

    public Map<String, Object> refreshToken(String refreshToken) throws SQLException {
        if (refreshToken == null || refreshToken.isBlank()) {
            throw new IllegalArgumentException("Le refresh token est requis.");
        }

        if (!jwtService.validateToken(refreshToken)) {
            throw new IllegalArgumentException("Refresh token invalide ou expiré.");
        }

        String userId = jwtService.extractUserId(refreshToken);
        String savedTokenInRedis = redisAuthService.getRefreshToken(userId);

        if (savedTokenInRedis == null || !savedTokenInRedis.equals(refreshToken)) {
            throw new IllegalArgumentException("Session expirée ou refresh token révoqué.");
        }

        String sql = "SELECT id, name, email, country, created_at FROM users WHERE id = ?";
        try (Connection conn = DriverManager.getConnection(postgresUrl, postgresUser, postgresPassword);
             PreparedStatement stmt = conn.prepareStatement(sql)) {

            stmt.setInt(1, Integer.parseInt(userId));
            try (ResultSet rs = stmt.executeQuery()) {
                if (rs.next()) {
                    String name = rs.getString("name");
                    String email = rs.getString("email");

                    // Rotation du Refresh Token : Nouveau JWT + Nouveau Refresh Token
                    String newAccessToken = jwtService.generateAccessToken(userId, email, name, "DATA_ENGINEER");
                    String newRefreshToken = jwtService.generateRefreshToken(userId);

                    redisAuthService.saveRefreshToken(userId, newRefreshToken, jwtService.getRefreshTokenExpirationMs());

                    Map<String, Object> user = new LinkedHashMap<>();
                    user.put("id", rs.getInt("id"));
                    user.put("name", name);
                    user.put("email", email);
                    user.put("country", rs.getString("country"));
                    user.put("created_at", rs.getTimestamp("created_at"));
                    user.put("token", newAccessToken);
                    user.put("accessToken", newAccessToken);
                    user.put("refreshToken", newRefreshToken);

                    Map<String, Object> response = new LinkedHashMap<>();
                    response.put("accessToken", newAccessToken);
                    response.put("refreshToken", newRefreshToken);
                    response.put("user", user);
                    return response;
                }
            }
        }
        throw new IllegalArgumentException("Utilisateur introuvable pour ce token.");
    }

    public void logout(String authHeader) {
        if (authHeader == null || !authHeader.startsWith("Bearer ")) return;
        String token = authHeader.substring(7).trim();

        try {
            String jti = jwtService.extractJti(token);
            String userId = jwtService.extractUserId(token);
            long remainingMs = jwtService.extractRemainingExpirationMs(token);

            // 1. Placer le JWT dans la Blacklist Redis jusqu'à son expiration naturelle
            if (jti != null && remainingMs > 0) {
                redisAuthService.blacklistAccessToken(jti, remainingMs);
            }

            // 2. Supprimer le Refresh Token de Redis pour empêcher tout nouveau renouvellement
            if (userId != null) {
                redisAuthService.deleteRefreshToken(userId);
            }
        } catch (Exception e) {
            System.err.println("Notice: Erreur lors de la révocation du token: " + e.getMessage());
        }
    }

    public List<Map<String, Object>> getDemoAccounts() throws SQLException {
        String sql = "SELECT id, name, email, country, 'password123' AS sample_password FROM users ORDER BY id ASC";
        List<Map<String, Object>> list = new ArrayList<>();

        try (Connection conn = DriverManager.getConnection(postgresUrl, postgresUser, postgresPassword);
             PreparedStatement stmt = conn.prepareStatement(sql);
             ResultSet rs = stmt.executeQuery()) {

            while (rs.next()) {
                Map<String, Object> u = new LinkedHashMap<>();
                u.put("id", rs.getInt("id"));
                u.put("name", rs.getString("name"));
                u.put("email", rs.getString("email"));
                u.put("country", rs.getString("country"));
                u.put("sample_password", rs.getString("sample_password"));
                list.add(u);
            }
        }
        return list;
    }
}
