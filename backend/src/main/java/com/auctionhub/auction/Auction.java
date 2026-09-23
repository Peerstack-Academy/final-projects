package com.auctionhub.auction;

import com.auctionhub.listing.Listing;
import com.auctionhub.user.User;
import jakarta.persistence.*;
import lombok.*;

import java.math.BigDecimal;
import java.time.Instant;

@Entity
@Table(name = "auctions")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Auction {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    private Listing listing;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private AuctionStatus status;

    @Column(nullable = false, precision = 19, scale = 2)
    private BigDecimal startPriceUsd;

    @Column(nullable = false, precision = 19, scale = 2)
    private BigDecimal currentPriceUsd;

    @Column(nullable = false, precision = 19, scale = 2)
    private BigDecimal minBidIncrementUsd;

    @Column(nullable = false)
    private int bidCount;

    private boolean buyItNowEnabled;

    @Column(precision = 19, scale = 2)
    private BigDecimal buyItNowPriceUsd;

    @Column(nullable = false)
    private Instant endTime;

    private Instant scheduledStart;

    @ManyToOne(fetch = FetchType.LAZY)
    private User winner;

    @Column(precision = 19, scale = 2)
    private BigDecimal winningBidUsd;

    @Version
    private Long version;
}
