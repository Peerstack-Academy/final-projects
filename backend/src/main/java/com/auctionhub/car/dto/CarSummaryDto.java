package com.auctionhub.car.dto;

import com.auctionhub.car.Car;

public record CarSummaryDto(
        String vin,
        String make,
        String model,
        int year,
        Long mileage,
        String condition,
        String titleStatus,
        String body,
        String transmission,
        String fuel,
        String drivetrain,
        Integer cylinders,
        String color
) {
    public static CarSummaryDto from(Car car) {
        return new CarSummaryDto(
                car.getVin(),
                car.getMake(),
                car.getModel(),
                car.getYear(),
                car.getMileage(),
                car.getCondition() != null ? car.getCondition().name() : null,
                car.getTitleStatus(),
                car.getBody(),
                car.getTransmission(),
                car.getFuel(),
                car.getDrivetrain(),
                car.getCylinders(),
                car.getColor()
        );
    }
}
