package com.auctionhub.bid;

import com.auctionhub.exception.BidRateLimitExceededException;
import com.github.benmanes.caffeine.cache.Cache;
import com.github.benmanes.caffeine.cache.Caffeine;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Component
public class RateLimitGuard {

    private final int maxAttempts;
    private final Cache<String, ConcurrentHashMap<Long, AtomicInteger>> cache;

    public RateLimitGuard(
            @Value("${auctionhub.bid.rate-limit.max-attempts}") int maxAttempts,
            @Value("${auctionhub.bid.rate-limit.window-seconds}") long windowSeconds
    ) {
        this.maxAttempts = maxAttempts;
        this.cache = Caffeine.newBuilder()
                .expireAfterWrite(windowSeconds, TimeUnit.SECONDS)
                .build();
    }

    public void check(Long userId, Long auctionId) {
        String key = userId + ":" + auctionId;
        var window = cache.get(key, k -> new ConcurrentHashMap<>());
        var counter = window.computeIfAbsent(auctionId, k -> new AtomicInteger(0));
        if (counter.incrementAndGet() > maxAttempts) {
            throw new BidRateLimitExceededException();
        }
    }
}
