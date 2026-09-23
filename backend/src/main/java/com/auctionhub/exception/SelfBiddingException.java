package com.auctionhub.exception;

public class SelfBiddingException extends RuntimeException {
    public SelfBiddingException() {
        super("Owners cannot bid on their own listings");
    }
}
