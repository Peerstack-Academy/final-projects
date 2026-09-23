package com.auctionhub.auction;

import com.auctionhub.auction.dto.AuctionDetailResponse;
import com.auctionhub.auction.dto.AuctionSummaryResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/auctions")
@RequiredArgsConstructor
public class AuctionController {

    private final AuctionService auctionService;

    @GetMapping("/{id}")
    public ResponseEntity<AuctionDetailResponse> getById(@PathVariable Long id) {
        return ResponseEntity.ok(auctionService.getById(id));
    }

    @GetMapping("/saleroom/today")
    public ResponseEntity<List<AuctionSummaryResponse>> getTodaySaleroom() {
        return ResponseEntity.ok(auctionService.getTodaySaleroom());
    }
}
