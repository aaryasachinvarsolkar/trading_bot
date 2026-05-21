"""
Input validators for the Binance Futures Trading Bot.

Each validator raises ValidationError on failure, so callers can
catch a single exception type for all user-input problems.
"""

from typing import Optional

from bot.exceptions import ValidationError
from bot.logging_config import logger

# ── Allowed constant sets ───────────────────────────────────────────────────────
VALID_SIDES: set[str] = {"BUY", "SELL"}
VALID_ORDER_TYPES: set[str] = {"MARKET", "LIMIT", "STOP_LIMIT"}


def validate_symbol(symbol: str) -> str:
    """
    Validate the trading symbol.

    Args:
        symbol: Trading pair string, e.g. 'BTCUSDT'.

    Returns:
        Uppercased, stripped symbol.

    Raises:
        ValidationError: If the symbol is empty or whitespace-only.
    """
    symbol = symbol.strip().upper()
    if not symbol:
        logger.error("Validation failed: symbol is empty")
        raise ValidationError("Symbol cannot be empty. Example: BTCUSDT")
    logger.debug("Symbol validated: %s", symbol)
    return symbol


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Args:
        side: Order direction — must be 'BUY' or 'SELL' (case-insensitive).

    Returns:
        Uppercased side string.

    Raises:
        ValidationError: If the side is not 'BUY' or 'SELL'.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        logger.error("Validation failed: invalid side '%s'", side)
        raise ValidationError(
            f"Side must be one of {VALID_SIDES}. Received: '{side}'"
        )
    logger.debug("Side validated: %s", side)
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type: Order kind — must be 'MARKET' or 'LIMIT' (case-insensitive).

    Returns:
        Uppercased order-type string.

    Raises:
        ValidationError: If the order type is not 'MARKET' or 'LIMIT'.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        logger.error("Validation failed: invalid order type '%s'", order_type)
        raise ValidationError(
            f"Order type must be one of {VALID_ORDER_TYPES}. Received: '{order_type}'"
        )
    logger.debug("Order type validated: %s", order_type)
    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Validate the order quantity.

    Args:
        quantity: Number of units to buy/sell. Must be > 0.

    Returns:
        The validated quantity as float.

    Raises:
        ValidationError: If quantity is zero or negative.
    """
    if quantity <= 0:
        logger.error("Validation failed: quantity %s is not > 0", quantity)
        raise ValidationError(
            f"Quantity must be greater than 0. Received: {quantity}"
        )
    logger.debug("Quantity validated: %s", quantity)
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the order price for LIMIT and STOP_LIMIT orders.

    Args:
        price: Limit price. Must be provided and > 0 for LIMIT/STOP_LIMIT orders.
        order_type: The (already-validated) order type string.

    Returns:
        The validated price, or None for MARKET orders.

    Raises:
        ValidationError: If a LIMIT/STOP_LIMIT order is missing a price, or
                         if the supplied price is zero/negative.
    """
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None:
            logger.error("Validation failed: price is required for %s orders", order_type)
            raise ValidationError(
                f"Price is required for {order_type} orders. Use --price <value>."
            )
        if price <= 0:
            logger.error("Validation failed: price %s is not > 0", price)
            raise ValidationError(
                f"Price must be greater than 0. Received: {price}"
            )
        logger.debug("Price validated: %s", price)
        return price

    logger.debug("Price not required for MARKET order — skipping price validation")
    return None


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the stop price for STOP_LIMIT orders.

    Args:
        stop_price: Trigger price. Required and must be > 0 for STOP_LIMIT orders.
        order_type: The (already-validated) order type string.

    Returns:
        The validated stop price, or None for non-STOP_LIMIT orders.

    Raises:
        ValidationError: If a STOP_LIMIT order is missing a stop price, or
                         if the supplied stop price is zero/negative.
    """
    if order_type == "STOP_LIMIT":
        if stop_price is None:
            logger.error("Validation failed: stop_price is required for STOP_LIMIT orders")
            raise ValidationError(
                "Stop price is required for STOP_LIMIT orders. Use --stop-price <value>."
            )
        if stop_price <= 0:
            logger.error("Validation failed: stop_price %s is not > 0", stop_price)
            raise ValidationError(
                f"Stop price must be greater than 0. Received: {stop_price}"
            )
        logger.debug("Stop price validated: %s", stop_price)
        return stop_price

    logger.debug("Stop price not required for %s order — skipping", order_type)
    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """
    Run all validators and return a clean, validated parameters dictionary.

    Args:
        symbol:     Trading pair (e.g. 'BTCUSDT').
        side:       'BUY' or 'SELL'.
        order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT'.
        quantity:   Number of units.
        price:      Limit price (required for LIMIT and STOP_LIMIT orders).
        stop_price: Trigger price (required for STOP_LIMIT orders).

    Returns:
        dict: Validated and normalised order parameters.

    Raises:
        ValidationError: On the first validation failure encountered.
    """
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    validated_price = validate_price(price, validated_type)
    validated_stop_price = validate_stop_price(stop_price, validated_type)

    return {
        "symbol":     validated_symbol,
        "side":       validated_side,
        "order_type": validated_type,
        "quantity":   validated_quantity,
        "price":      validated_price,
        "stop_price": validated_stop_price,
    }
