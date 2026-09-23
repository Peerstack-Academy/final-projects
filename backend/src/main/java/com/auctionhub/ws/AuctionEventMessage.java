package com.auctionhub.ws;

public record AuctionEventMessage(
        String event,
        Long auctionId,
        Object payload
) {}
