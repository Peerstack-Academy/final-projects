package com.auctionhub.config;

import com.auctionhub.auction.Auction;
import com.auctionhub.auction.AuctionRepository;
import com.auctionhub.auction.AuctionStatus;
import com.auctionhub.car.Car;
import com.auctionhub.car.CarCondition;
import com.auctionhub.car.CarRepository;
import com.auctionhub.listing.Listing;
import com.auctionhub.listing.ListingRepository;
import com.auctionhub.user.User;
import com.auctionhub.user.UserRepository;
import com.auctionhub.user.UserRole;
import lombok.RequiredArgsConstructor;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.temporal.ChronoUnit;

@Configuration
@RequiredArgsConstructor
public class DataBootstrap {

    private final PasswordEncoder passwordEncoder;

    @Bean
    @Profile("!test")
    CommandLineRunner seed(
            UserRepository users,
            CarRepository cars,
            ListingRepository listings,
            AuctionRepository auctions
    ) {
        return args -> {
            if (auctions.count() > 0) return;

            User owner = users.save(User.builder()
                    .email("owner@auctionhub.dev")
                    .passwordHash(passwordEncoder.encode("password"))
                    .displayName("Marlowe R.")
                    .role(UserRole.USER)
                    .build());

            Car shelby = cars.save(Car.builder()
                    .vin("KF7R02C148273A")
                    .make("Shelby")
                    .model("GT500")
                    .year(1967)
                    .mileage(42150L)
                    .condition(CarCondition.RUNS_DRIVES)
                    .titleStatus("CLEAN")
                    .body("Fastback Coupe")
                    .transmission("MANUAL")
                    .fuel("GASOLINE")
                    .drivetrain("RWD")
                    .cylinders(8)
                    .color("Nightmist Blue")
                    .build());

            Listing shelbyListing = listings.save(Listing.builder()
                    .lotNumber("014")
                    .title("1967 Shelby GT500")
                    .marque("Shelby")
                    .description("A matching-numbers GT500 fastback finished in its factory Nightmist Blue. Documented ownership history, recent mechanical sympathetic recommissioning, and a clean title.")
                    .owner(owner)
                    .car(shelby)
                    .build());

            auctions.save(Auction.builder()
                    .listing(shelbyListing)
                    .status(AuctionStatus.LIVE)
                    .startPriceUsd(new BigDecimal("85000.00"))
                    .currentPriceUsd(new BigDecimal("112500.00"))
                    .minBidIncrementUsd(new BigDecimal("2500.00"))
                    .bidCount(9)
                    .buyItNowEnabled(false)
                    .endTime(Instant.now().plus(9, ChronoUnit.MINUTES))
                    .build());

            Car porsche = cars.save(Car.builder()
                    .vin("WP0AC2A91MS275514")
                    .make("Porsche")
                    .model("911 GT3")
                    .year(2021)
                    .mileage(3120L)
                    .condition(CarCondition.RUNS_DRIVES)
                    .titleStatus("CLEAN")
                    .body("Coupe")
                    .transmission("MANUAL")
                    .fuel("GASOLINE")
                    .drivetrain("RWD")
                    .cylinders(6)
                    .color("GT Silver Metallic")
                    .build());

            Listing porscheListing = listings.save(Listing.builder()
                    .lotNumber("022")
                    .title("2021 Porsche 911 GT3")
                    .marque("Porsche")
                    .description("A 992-generation GT3 specified with the six-speed manual and lightweight Clubsport package. Delivery-mile example, never tracked, with a complete tool kit and books.")
                    .owner(owner)
                    .car(porsche)
                    .build());

            auctions.save(Auction.builder()
                    .listing(porscheListing)
                    .status(AuctionStatus.LIVE)
                    .startPriceUsd(new BigDecimal("145000.00"))
                    .currentPriceUsd(new BigDecimal("145000.00"))
                    .minBidIncrementUsd(new BigDecimal("5000.00"))
                    .bidCount(0)
                    .buyItNowEnabled(true)
                    .buyItNowPriceUsd(new BigDecimal("219000.00"))
                    .endTime(Instant.now().plus(15, ChronoUnit.MINUTES))
                    .build());
        };
    }
}
