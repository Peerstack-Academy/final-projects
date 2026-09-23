package com.auctionhub.exception;

public class BidRateLimitExceededException extends RuntimeException {
    public BidRateLimitExceededException() {
        super("Too many bid attempts — please wait before trying again");
    }
}
