package com.auctionhub.bid.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

public record PlaceBidRequest(
        @NotNull
        @NotBlank
        @Pattern(regexp = "^\\d+(\\.\\d{1,2})?$", message = "amount must be a positive decimal with at most 2 decimal places")
        String amount,

        @NotBlank
        String currency,

        @NotNull
        com.auctionhub.bid.BidSource source
) {}
