package com.rufat.onlineshopping.dto;

import lombok.Data;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

@Data
public class AddToCartRequest {
	@NotNull(message = "Product ID is required")
	private Long productId;
	@NotNull(message = "Quantity is required")
	@Positive(message = "Quantity must be greater than zero")
	private Integer quantity;
}
