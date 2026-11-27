package com.example.demo.service;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;

@Service
public class RedisAuthService {

    private final StringRedisTemplate redisTemplate;

    private static final String PREFIX_REFRESH = "auth:refresh:";
    private static final String PREFIX_BLACKLIST = "auth:blacklist:";
    private static final String PREFIX_LOCK = "lock:ingest:";

    @Autowired(required = false)
    public RedisAuthService(StringRedisTemplate redisTemplate) {
        this.redisTemplate = redisTemplate;
    }

    public void saveRefreshToken(String userId, String token, long durationMs) {
        if (redisTemplate == null) return;
        try {
            redisTemplate.opsForValue().set(
                    PREFIX_REFRESH + userId,
                    token,
                    Duration.ofMillis(durationMs)
            );
        } catch (Exception e) {
            System.err.println("Notice: Redis saveRefreshToken: " + e.getMessage());
        }
    }

    public String getRefreshToken(String userId) {
        if (redisTemplate == null) return null;
        try {
            return redisTemplate.opsForValue().get(PREFIX_REFRESH + userId);
        } catch (Exception e) {
            System.err.println("Notice: Redis getRefreshToken: " + e.getMessage());
            return null;
        }
    }

    public void deleteRefreshToken(String userId) {
        if (redisTemplate == null) return;
        try {
            redisTemplate.delete(PREFIX_REFRESH + userId);
        } catch (Exception e) {
            System.err.println("Notice: Redis deleteRefreshToken: " + e.getMessage());
        }
    }

    public void blacklistAccessToken(String jti, long ttlMs) {
        if (redisTemplate == null || jti == null || ttlMs <= 0) return;
        try {
            redisTemplate.opsForValue().set(
                    PREFIX_BLACKLIST + jti,
                    "revoked",
                    Duration.ofMillis(ttlMs)
            );
        } catch (Exception e) {
            System.err.println("Notice: Redis blacklistAccessToken: " + e.getMessage());
        }
    }

    public boolean isBlacklisted(String jti) {
        if (redisTemplate == null || jti == null) return false;
        try {
            Boolean exists = redisTemplate.hasKey(PREFIX_BLACKLIST + jti);
            return Boolean.TRUE.equals(exists);
        } catch (Exception e) {
            return false;
        }
    }

    // =========================================================================
    // VERROUS DISTRIBUÉS ANTI-COLLISION (POUR STEP 3 INGESTION)
    // =========================================================================

    public boolean acquireLock(String resource, String lockOwner, long ttlSeconds) {
        if (redisTemplate == null) return true; // Fallback si Redis non connecté
        try {
            String key = PREFIX_LOCK + resource;
            Boolean acquired = redisTemplate.opsForValue().setIfAbsent(
                    key,
                    lockOwner,
                    Duration.ofSeconds(ttlSeconds)
            );
            return Boolean.TRUE.equals(acquired);
        } catch (Exception e) {
            System.err.println("Notice: Redis acquireLock error: " + e.getMessage());
            return true;
        }
    }

    public void releaseLock(String resource, String lockOwner) {
        if (redisTemplate == null) return;
        try {
            String key = PREFIX_LOCK + resource;
            String currentOwner = redisTemplate.opsForValue().get(key);
            if (lockOwner != null && lockOwner.equals(currentOwner)) {
                redisTemplate.delete(key);
            }
        } catch (Exception e) {
            System.err.println("Notice: Redis releaseLock error: " + e.getMessage());
        }
    }

    public String getLockOwner(String resource) {
        if (redisTemplate == null) return null;
        try {
            return redisTemplate.opsForValue().get(PREFIX_LOCK + resource);
        } catch (Exception e) {
            return null;
        }
    }
}
