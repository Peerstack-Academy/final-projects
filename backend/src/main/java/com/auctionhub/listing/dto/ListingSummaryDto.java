package com.auctionhub.listing.dto;

import com.auctionhub.car.dto.CarSummaryDto;
import com.auctionhub.listing.Listing;

import java.util.List;

public record ListingSummaryDto(
        Long id,
        String lotNumber,
        String title,
        String marque,
        String description,
        Long ownerUserId,
        String ownerDisplayName,
        List<ListingImageDto> images,
        CarSummaryDto car
) {
    public record ListingImageDto(String storageKey, int sortOrder) {}

    public static ListingSummaryDto from(Listing listing) {
        return new ListingSummaryDto(
                listing.getId(),
                listing.getLotNumber(),
                listing.getTitle(),
                listing.getMarque(),
                listing.getDescription(),
                listing.getOwner().getId(),
                listing.getOwner().getDisplayName(),
                listing.getImages().stream()
                        .map(img -> new ListingImageDto(img.getStorageKey(), img.getSortOrder()))
                        .toList(),
                CarSummaryDto.from(listing.getCar())
        );
    }
}
