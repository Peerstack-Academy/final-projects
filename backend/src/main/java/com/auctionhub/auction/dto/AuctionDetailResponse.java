package com.auctionhub.auction.dto;

import com.auctionhub.auction.Auction;
import com.auctionhub.listing.dto.ListingSummaryDto;
import com.auctionhub.shared.MoneyDto;

import java.time.Instant;

public record AuctionDetailResponse(
        Long id,
        ListingSummaryDto listing,
        String status,
        MoneyDto currentPrice,
        MoneyDto startPrice,
        MoneyDto minBidIncrement,
        int bidCount,
        boolean buyItNowEnabled,
        MoneyDto buyItNowPrice,
        Instant endTime,
        Instant scheduledStart,
        Long winnerUserId,
        String winnerDisplayName,
        MoneyDto winningBid,
        Instant serverTime
) {
    public static AuctionDetailResponse from(Auction auction) {
        return new AuctionDetailResponse(
                auction.getId(),
                ListingSummaryDto.from(auction.getListing()),
                auction.getStatus().name(),
                MoneyDto.ofUsd(auction.getCurrentPriceUsd()),
                MoneyDto.ofUsd(auction.getStartPriceUsd()),
                MoneyDto.ofUsd(auction.getMinBidIncrementUsd()),
                auction.getBidCount(),
                auction.isBuyItNowEnabled(),
                auction.getBuyItNowPriceUsd() != null ? MoneyDto.ofUsd(auction.getBuyItNowPriceUsd()) : null,
                auction.getEndTime(),
                auction.getScheduledStart(),
                auction.getWinner() != null ? auction.getWinner().getId() : null,
                auction.getWinner() != null ? auction.getWinner().getDisplayName() : null,
                auction.getWinningBidUsd() != null ? MoneyDto.ofUsd(auction.getWinningBidUsd()) : null,
                Instant.now()
        );
    }
}
