package com.auctionhub.bid;

import com.auctionhub.auction.Auction;
import com.auctionhub.auction.AuctionRepository;
import com.auctionhub.auction.AuctionStatus;
import com.auctionhub.auction.dto.AuctionDetailResponse;
import com.auctionhub.bid.dto.BidResponse;
import com.auctionhub.bid.dto.PlaceBidRequest;
import com.auctionhub.exception.AuctionNotLiveException;
import com.auctionhub.exception.SelfBiddingException;
import com.auctionhub.shared.MoneyDto;
import com.auctionhub.shared.PageResponse;
import com.auctionhub.user.User;
import com.auctionhub.user.UserRepository;
import com.auctionhub.ws.AuctionEventMessage;
import jakarta.persistence.EntityNotFoundException;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.PageRequest;
import org.springframework.messaging.simp.SimpMessageSendingOperations;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.Instant;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class BidService {

    private final BidRepository bidRepository;
    private final AuctionRepository auctionRepository;
    private final UserRepository userRepository;
    private final RateLimitGuard rateLimitGuard;
    private final SimpMessageSendingOperations messagingTemplate;

    @Value("${auctionhub.bid.max-usd}")
    private BigDecimal maxBidUsd;

    private static final int MAX_PAGE_SIZE = 50;

    @Transactional(readOnly = true)
    public PageResponse<BidResponse> getBids(Long auctionId, int page, int size) {
        int cappedSize = Math.min(size, MAX_PAGE_SIZE);
        var pageResult = bidRepository.findByAuctionId(auctionId, PageRequest.of(page, cappedSize));
        return PageResponse.from(pageResult.map(BidResponse::from));
    }

    @Transactional
    public BidResponse placeBid(Long auctionId, Long userId, @Valid PlaceBidRequest req) {
        rateLimitGuard.check(userId, auctionId);

        Auction auction = auctionRepository.findById(auctionId)
                .orElseThrow(() -> new EntityNotFoundException("Auction not found: " + auctionId));

        if (auction.getStatus() != AuctionStatus.LIVE) {
            throw new AuctionNotLiveException();
        }

        User bidder = userRepository.findById(userId)
                .orElseThrow(() -> new EntityNotFoundException("User not found: " + userId));

        if (auction.getListing().getOwner().getId().equals(userId)) {
            throw new SelfBiddingException();
        }

        BigDecimal amount = new BigDecimal(req.amount()).setScale(2, RoundingMode.UNNECESSARY);

        validateBidAmount(amount, auction);

        Bid bid = Bid.builder()
                .auction(auction)
                .bidder(bidder)
                .amountUsd(amount)
                .source(req.source())
                .createdAt(Instant.now())
                .build();

        bidRepository.save(bid);

        auction.setCurrentPriceUsd(amount);
        auction.setBidCount(auction.getBidCount() + 1);
        auctionRepository.save(auction);

        BidResponse response = BidResponse.from(bid);

        messagingTemplate.convertAndSend(
                "/topic/auctions/" + auctionId,
                new AuctionEventMessage("BID_PLACED", auctionId, Map.of(
                        "bidId", bid.getId(),
                        "amount", MoneyDto.ofUsd(amount),
                        "bidderDisplayName", response.bidderDisplayName(),
                        "source", bid.getSource().name(),
                        "bidCount", auction.getBidCount(),
                        "createdAt", bid.getCreatedAt()
                ))
        );

        return response;
    }

    @Transactional
    public AuctionDetailResponse executeBuyItNow(Long auctionId, Long userId) {
        Auction auction = auctionRepository.findById(auctionId)
                .orElseThrow(() -> new EntityNotFoundException("Auction not found: " + auctionId));

        if (auction.getStatus() != AuctionStatus.LIVE) {
            throw new AuctionNotLiveException();
        }

        if (!auction.isBuyItNowEnabled() || auction.getBidCount() > 0) {
            throw new IllegalStateException("Buy It Now is not available");
        }

        User buyer = userRepository.findById(userId)
                .orElseThrow(() -> new EntityNotFoundException("User not found: " + userId));

        if (auction.getListing().getOwner().getId().equals(userId)) {
            throw new SelfBiddingException();
        }

        BigDecimal binPrice = auction.getBuyItNowPriceUsd();

        Bid bid = Bid.builder()
                .auction(auction)
                .bidder(buyer)
                .amountUsd(binPrice)
                .source(BidSource.BUY_IT_NOW)
                .createdAt(Instant.now())
                .build();

        bidRepository.save(bid);

        auction.setCurrentPriceUsd(binPrice);
        auction.setBidCount(auction.getBidCount() + 1);
        auction.setStatus(AuctionStatus.ENDED);
        auction.setWinner(buyer);
        auction.setWinningBidUsd(binPrice);
        auctionRepository.save(auction);

        messagingTemplate.convertAndSend(
                "/topic/auctions/" + auctionId,
                new AuctionEventMessage("BUY_IT_NOW_EXECUTED", auctionId, Map.of(
                        "amount", MoneyDto.ofUsd(binPrice),
                        "buyerDisplayName", buyer.getDisplayName(),
                        "executedAt", Instant.now()
                ))
        );

        return AuctionDetailResponse.from(auction);
    }

    private void validateBidAmount(BigDecimal amount, Auction auction) {
        if (amount.compareTo(BigDecimal.ZERO) <= 0) {
            throw new IllegalArgumentException("Bid amount must be positive");
        }
        if (amount.scale() > 2) {
            throw new IllegalArgumentException("Bid amount must have at most 2 decimal places");
        }
        if (amount.compareTo(maxBidUsd) > 0) {
            throw new IllegalArgumentException("Bid amount exceeds maximum allowed");
        }
        BigDecimal minimum = auction.getCurrentPriceUsd().add(auction.getMinBidIncrementUsd());
        if (amount.compareTo(minimum) < 0) {
            throw new IllegalArgumentException("Bid must be at least " + minimum.toPlainString());
        }
    }
}
