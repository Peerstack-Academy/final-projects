package com.auctionhub.auction;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.time.Instant;
import java.util.List;

public interface AuctionRepository extends JpaRepository<Auction, Long> {

    @Query("SELECT a FROM Auction a JOIN FETCH a.listing l JOIN FETCH l.owner JOIN FETCH l.car " +
           "WHERE a.endTime > :cutoff OR a.status IN ('LIVE','SCHEDULED') " +
           "ORDER BY a.endTime ASC")
    List<Auction> findTodaySaleroom(Instant cutoff);
}
