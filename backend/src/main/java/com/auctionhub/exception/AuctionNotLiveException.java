package com.auctionhub.exception;

public class AuctionNotLiveException extends RuntimeException {
    public AuctionNotLiveException() {
        super("Auction is not currently live");
    }
}
