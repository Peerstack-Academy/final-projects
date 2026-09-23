package com.auctionhub.bid.dto;

import com.auctionhub.bid.Bid;
import com.auctionhub.shared.MoneyDto;

import java.time.Instant;

public record BidResponse(
        Long id,
        MoneyDto amount,
        String bidderDisplayName,
        String source,
        Instant createdAt
) {
    public static BidResponse from(Bid bid) {
        String masked = maskDisplayName(bid.getBidder().getDisplayName());
        return new BidResponse(
                bid.getId(),
                MoneyDto.ofUsd(bid.getAmountUsd()),
                masked,
                bid.getSource().name(),
                bid.getCreatedAt()
        );
    }

    private static String maskDisplayName(String name) {
        if (name == null || name.isBlank()) return "—";
        String[] parts = name.trim().split("\\s+");
        if (parts.length == 1) {
            String p = parts[0];
            return p.length() <= 2 ? p : p.charAt(0) + "*** " + p.charAt(p.length() - 1);
        }
        return parts[0] + " " + parts[parts.length - 1].charAt(0) + ".";
    }
}
