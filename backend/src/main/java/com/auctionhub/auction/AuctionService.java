package com.auctionhub.auction;

import com.auctionhub.auction.dto.AuctionDetailResponse;
import com.auctionhub.auction.dto.AuctionSummaryResponse;
import jakarta.persistence.EntityNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.List;

@Service
@RequiredArgsConstructor
public class AuctionService {

    private final AuctionRepository auctionRepository;

    @Transactional(readOnly = true)
    public AuctionDetailResponse getById(Long id) {
        Auction auction = auctionRepository.findById(id)
                .orElseThrow(() -> new EntityNotFoundException("Auction not found: " + id));
        return AuctionDetailResponse.from(auction);
    }

    @Transactional(readOnly = true)
    public List<AuctionSummaryResponse> getTodaySaleroom() {
        Instant cutoff = Instant.now().minus(24, ChronoUnit.HOURS);
        return auctionRepository.findTodaySaleroom(cutoff)
                .stream()
                .map(AuctionSummaryResponse::from)
                .toList();
    }

    @Transactional
    public Auction requireLive(Long id) {
        Auction auction = auctionRepository.findById(id)
                .orElseThrow(() -> new EntityNotFoundException("Auction not found: " + id));
        if (auction.getStatus() != AuctionStatus.LIVE) {
            throw new com.auctionhub.exception.AuctionNotLiveException();
        }
        return auction;
    }

    @Transactional
    public void save(Auction auction) {
        auctionRepository.save(auction);
    }
}
