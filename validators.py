"""Input validation for trading bot parameters."""

import re
from typing import Optional, Tuple
from decimal import Decimal, InvalidOperation

from .logging_config import logger


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate trading pair symbol.
    
    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT)
    
    Returns:
        Validated symbol in uppercase
    
    Raises:
        ValidationError: If symbol format is invalid
    """
    if not symbol:
        raise ValidationError("Symbol cannot be empty")
    
    symbol = symbol.upper().strip()
    
    # Basic pattern: 3-12 chars, letters and numbers only, typically ends with USDT
    pattern = r"^[A-Z0-9]{3,12}$"
    if not re.match(pattern, symbol):
        raise ValidationError(
            f"Invalid symbol format: {symbol}. Expected format like 'BTCUSDT'"
        )
    
    logger.info(f"Validated symbol: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.
    
    Args:
        side: Order side (BUY or SELL)
    
    Returns:
        Validated side in uppercase
    
    Raises:
        ValidationError: If side is not BUY or SELL
    """
    if not side:
        raise ValidationError("Side cannot be empty")
    
    side = side.upper().strip()
    
    if side not in ["BUY", "SELL"]:
        raise ValidationError(
            f"Invalid side: {side}. Must be either 'BUY' or 'SELL'"
        )
    
    logger.info(f"Validated side: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.
    
    Args:
        order_type: Order type (MARKET or LIMIT)
    
    Returns:
        Validated order type in uppercase
    
    Raises:
        ValidationError: If order type is not MARKET or LIMIT
    """
    if not order_type:
        raise ValidationError("Order type cannot be empty")
    
    order_type = order_type.upper().strip()
    
    if order_type not in ["MARKET", "LIMIT"]:
        raise ValidationError(
            f"Invalid order type: {order_type}. Must be either 'MARKET' or 'LIMIT'"
        )
    
    logger.info(f"Validated order type: {order_type}")
    return order_type


def validate_quantity(quantity: str) -> Decimal:
    """
    Validate order quantity.
    
    Args:
        quantity: Order quantity as string
    
    Returns:
        Validated quantity as Decimal
    
    Raises:
        ValidationError: If quantity is invalid
    """
    if not quantity:
        raise ValidationError("Quantity cannot be empty")
    
    try:
        qty = Decimal(quantity.strip())
        
        if qty <= 0:
            raise ValidationError("Quantity must be greater than 0")
        
        # Check for reasonable maximum (adjust based on your needs)
        if qty > 1_000_000:
            raise ValidationError(
                f"Quantity {qty} seems too large. Maximum allowed is 1,000,000"
            )
        
        logger.info(f"Validated quantity: {qty}")
        return qty
        
    except (InvalidOperation, ValueError):
        raise ValidationError(
            f"Invalid quantity format: {quantity}. Must be a positive number"
        )


def validate_price(price: str, required_for: str = "LIMIT") -> Decimal:
    """
    Validate order price.
    
    Args:
        price: Order price as string
        required_for: Order type that requires price
    
    Returns:
        Validated price as Decimal
    
    Raises:
        ValidationError: If price is invalid
    """
    if not price:
        raise ValidationError(f"Price is required for {required_for} orders")
    
    try:
        px = Decimal(price.strip())
        
        if px <= 0:
            raise ValidationError("Price must be greater than 0")
        
        # Check for reasonable maximum
        if px > 10_000_000:
            raise ValidationError(
                f"Price {px} seems too large. Maximum allowed is 10,000,000"
            )
        
        logger.info(f"Validated price: {px}")
        return px
        
    except (InvalidOperation, ValueError):
        raise ValidationError(
            f"Invalid price format: {price}. Must be a positive number"
        )


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
) -> Tuple[str, str, str, Decimal, Optional[Decimal]]:
    """
    Validate all order parameters together.
    
    Args:
        symbol: Trading pair symbol
        side: Order side (BUY/SELL)
        order_type: Order type (MARKET/LIMIT)
        quantity: Order quantity
        price: Order price (optional for MARKET, required for LIMIT)
    
    Returns:
        Tuple of validated parameters: (symbol, side, order_type, quantity, price)
    
    Raises:
        ValidationError: If any parameter is invalid
    """
    # Validate common parameters
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_order_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    
    # Price validation depends on order type
    validated_price = None
    if validated_order_type == "LIMIT":
        validated_price = validate_price(price, required_for="LIMIT")
    elif price:
        # If price provided for MARKET order, warn but accept
        logger.warning(
            f"Price {price} provided for MARKET order will be ignored"
        )
    
    return (
        validated_symbol,
        validated_side,
        validated_order_type,
        validated_quantity,
        validated_price,
    )
