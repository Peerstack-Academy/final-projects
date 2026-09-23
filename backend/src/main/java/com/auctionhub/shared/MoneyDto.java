package com.auctionhub.shared;

import java.math.BigDecimal;

public record MoneyDto(String amount, String currency) {

    public static MoneyDto ofUsd(BigDecimal amount) {
        return new MoneyDto(amount.setScale(2, java.math.RoundingMode.HALF_UP).toPlainString(), "USD");
    }

    public static MoneyDto ofUsd(String amount) {
        return ofUsd(new BigDecimal(amount));
    }

    public BigDecimal toBigDecimal() {
        return new BigDecimal(amount);
    }
}
