package com.auctionhub.bid;

import com.auctionhub.auction.dto.AuctionDetailResponse;
import com.auctionhub.bid.dto.BidResponse;
import com.auctionhub.bid.dto.PlaceBidRequest;
import com.auctionhub.shared.PageResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/auctions/{auctionId}")
@RequiredArgsConstructor
public class BidController {

    private final BidService bidService;

    @GetMapping("/bids")
    public ResponseEntity<PageResponse<BidResponse>> getBids(
            @PathVariable Long auctionId,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size
    ) {
        return ResponseEntity.ok(bidService.getBids(auctionId, page, size));
    }

    @PostMapping("/bids")
    public ResponseEntity<BidResponse> placeBid(
            @PathVariable Long auctionId,
            @RequestBody @Valid PlaceBidRequest req,
            Authentication auth
    ) {
        Long userId = (Long) auth.getPrincipal();
        return ResponseEntity.ok(bidService.placeBid(auctionId, userId, req));
    }

    @PostMapping("/buy-it-now")
    public ResponseEntity<AuctionDetailResponse> buyItNow(
            @PathVariable Long auctionId,
            Authentication auth
    ) {
        Long userId = (Long) auth.getPrincipal();
        return ResponseEntity.ok(bidService.executeBuyItNow(auctionId, userId));
    }
}
