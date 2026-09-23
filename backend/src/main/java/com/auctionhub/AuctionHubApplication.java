package com.auctionhub;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
public class AuctionHubApplication {
    public static void main(String[] args) {
        SpringApplication.run(AuctionHubApplication.class, args);
    }
}
