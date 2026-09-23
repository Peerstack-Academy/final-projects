package com.auctionhub.auction.dto;

import com.auctionhub.auction.Auction;
import com.auctionhub.shared.MoneyDto;

import java.time.Instant;

public record AuctionSummaryResponse(
        Long id,
        ListingRef listing,
        String status,
        MoneyDto currentPrice,
        MoneyDto startPrice,
        int bidCount,
        Instant endTime,
        Instant scheduledStart
) {
    public record ListingRef(Long id, String lotNumber, String title, String marque) {}

    public static AuctionSummaryResponse from(Auction auction) {
        var l = auction.getListing();
        return new AuctionSummaryResponse(
                auction.getId(),
                new ListingRef(l.getId(), l.getLotNumber(), l.getTitle(), l.getMarque()),
                auction.getStatus().name(),
                MoneyDto.ofUsd(auction.getCurrentPriceUsd()),
                MoneyDto.ofUsd(auction.getStartPriceUsd()),
                auction.getBidCount(),
                auction.getEndTime(),
                auction.getScheduledStart()
        );
    }
}
