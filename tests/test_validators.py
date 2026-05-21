"""
Unit tests for bot/validators.py

Tests every validator function individually and the composite
validate_all() function. All tests are self-contained — no network
calls, no Binance client, no .env file needed.
"""

import pytest

from bot.exceptions import ValidationError
from bot.validators import (
    validate_all,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


# ─────────────────────────────────────────────────────────────────────────────
# validate_symbol
# ─────────────────────────────────────────────────────────────────────────────

class TestValidateSymbol:
    def test_valid_symbol_uppercased(self):
        assert validate_symbol("btcusdt") == "BTCUSDT"

    def test_valid_symbol_already_upper(self):
        assert validate_symbol("ETHUSDT") == "ETHUSDT"

    def test_strips_whitespace(self):
        assert validate_symbol("  BTCUSDT  ") == "BTCUSDT"

    def test_empty_string_raises(self):
        with pytest.raises(ValidationError, match="cannot be empty"):
            validate_symbol("")

    def test_whitespace_only_raises(self):
        with pytest.raises(ValidationError, match="cannot be empty"):
            validate_symbol("   ")


# ─────────────────────────────────────────────────────────────────────────────
# validate_side
# ─────────────────────────────────────────────────────────────────────────────

class TestValidateSide:
    def test_buy_valid(self):
        assert validate_side("BUY") == "BUY"

    def test_sell_valid(self):
        assert validate_side("SELL") == "SELL"

    def test_lowercase_buy(self):
        assert validate_side("buy") == "BUY"

    def test_lowercase_sell(self):
        assert validate_side("sell") == "SELL"

    def test_mixed_case(self):
        assert validate_side("Buy") == "BUY"

    def test_invalid_side_raises(self):
        with pytest.raises(ValidationError, match="must be one of"):
            validate_side("HOLD")

    def test_empty_side_raises(self):
        with pytest.raises(ValidationError, match="must be one of"):
            validate_side("")


# ─────────────────────────────────────────────────────────────────────────────
# validate_order_type
# ─────────────────────────────────────────────────────────────────────────────

class TestValidateOrderType:
    def test_market_valid(self):
        assert validate_order_type("MARKET") == "MARKET"

    def test_limit_valid(self):
        assert validate_order_type("LIMIT") == "LIMIT"

    def test_lowercase_market(self):
        assert validate_order_type("market") == "MARKET"

    def test_lowercase_limit(self):
        assert validate_order_type("limit") == "LIMIT"

    def test_invalid_type_raises(self):
        with pytest.raises(ValidationError, match="must be one of"):
            validate_order_type("STOP")

    def test_empty_type_raises(self):
        with pytest.raises(ValidationError, match="must be one of"):
            validate_order_type("")


# ─────────────────────────────────────────────────────────────────────────────
# validate_quantity
# ─────────────────────────────────────────────────────────────────────────────

class TestValidateQuantity:
    def test_positive_quantity(self):
        assert validate_quantity(0.001) == 0.001

    def test_whole_number(self):
        assert validate_quantity(1.0) == 1.0

    def test_large_quantity(self):
        assert validate_quantity(1000.0) == 1000.0

    def test_zero_raises(self):
        with pytest.raises(ValidationError, match="greater than 0"):
            validate_quantity(0)

    def test_negative_raises(self):
        with pytest.raises(ValidationError, match="greater than 0"):
            validate_quantity(-0.5)

    def test_very_small_positive(self):
        assert validate_quantity(0.000001) == 0.000001


# ─────────────────────────────────────────────────────────────────────────────
# validate_price
# ─────────────────────────────────────────────────────────────────────────────

class TestValidatePrice:
    # ── LIMIT orders ──────────────────────────────────────────────────────────
    def test_limit_with_valid_price(self):
        assert validate_price(50000.0, "LIMIT") == 50000.0

    def test_limit_with_none_raises(self):
        with pytest.raises(ValidationError, match="required for LIMIT"):
            validate_price(None, "LIMIT")

    def test_limit_with_zero_price_raises(self):
        with pytest.raises(ValidationError, match="greater than 0"):
            validate_price(0, "LIMIT")

    def test_limit_with_negative_price_raises(self):
        with pytest.raises(ValidationError, match="greater than 0"):
            validate_price(-100.0, "LIMIT")

    # ── MARKET orders ─────────────────────────────────────────────────────────
    def test_market_with_none_price_returns_none(self):
        assert validate_price(None, "MARKET") is None

    def test_market_with_price_still_returns_none(self):
        # Price is ignored for MARKET orders — function returns None regardless
        assert validate_price(50000.0, "MARKET") is None


# ─────────────────────────────────────────────────────────────────────────────
# validate_all (integration)
# ─────────────────────────────────────────────────────────────────────────────

class TestValidateAll:
    def test_valid_market_order(self):
        result = validate_all(
            symbol="btcusdt",
            side="buy",
            order_type="market",
            quantity=0.001,
        )
        assert result == {
            "symbol": "BTCUSDT",
            "side": "BUY",
            "order_type": "MARKET",
            "quantity": 0.001,
            "price": None,
            "stop_price": None,
        }

    def test_valid_limit_order(self):
        result = validate_all(
            symbol="ETHUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity=0.5,
            price=3000.0,
        )
        assert result == {
            "symbol": "ETHUSDT",
            "side": "SELL",
            "order_type": "LIMIT",
            "quantity": 0.5,
            "price": 3000.0,
            "stop_price": None,
        }

    def test_invalid_symbol_propagates(self):
        with pytest.raises(ValidationError, match="cannot be empty"):
            validate_all(symbol="", side="BUY", order_type="MARKET", quantity=0.001)

    def test_invalid_side_propagates(self):
        with pytest.raises(ValidationError, match="must be one of"):
            validate_all(symbol="BTCUSDT", side="LONG", order_type="MARKET", quantity=0.001)

    def test_limit_missing_price_propagates(self):
        with pytest.raises(ValidationError, match="required for LIMIT"):
            validate_all(symbol="BTCUSDT", side="BUY", order_type="LIMIT", quantity=0.001)

    def test_zero_quantity_propagates(self):
        with pytest.raises(ValidationError, match="greater than 0"):
            validate_all(symbol="BTCUSDT", side="BUY", order_type="MARKET", quantity=0)


# ─────────────────────────────────────────────────────────────────────────────
# validate_stop_price
# ─────────────────────────────────────────────────────────────────────────────

from bot.validators import validate_stop_price


class TestValidateStopPrice:
    def test_stop_limit_with_valid_stop_price(self):
        assert validate_stop_price(76000.0, "STOP_LIMIT") == 76000.0

    def test_stop_limit_with_none_raises(self):
        with pytest.raises(ValidationError, match="Stop price is required"):
            validate_stop_price(None, "STOP_LIMIT")

    def test_stop_limit_with_zero_raises(self):
        with pytest.raises(ValidationError, match="greater than 0"):
            validate_stop_price(0, "STOP_LIMIT")

    def test_stop_limit_with_negative_raises(self):
        with pytest.raises(ValidationError, match="greater than 0"):
            validate_stop_price(-100.0, "STOP_LIMIT")

    def test_market_order_returns_none(self):
        assert validate_stop_price(None, "MARKET") is None

    def test_limit_order_returns_none(self):
        assert validate_stop_price(76000.0, "LIMIT") is None


class TestValidateAllStopLimit:
    def test_valid_stop_limit_order(self):
        result = validate_all(
            symbol="BTCUSDT",
            side="SELL",
            order_type="STOP_LIMIT",
            quantity=0.001,
            price=75000.0,
            stop_price=76000.0,
        )
        assert result["order_type"] == "STOP_LIMIT"
        assert result["price"] == 75000.0
        assert result["stop_price"] == 76000.0

    def test_stop_limit_missing_stop_price_raises(self):
        with pytest.raises(ValidationError, match="Stop price is required"):
            validate_all(
                symbol="BTCUSDT",
                side="SELL",
                order_type="STOP_LIMIT",
                quantity=0.001,
                price=75000.0,
            )

    def test_stop_limit_missing_price_raises(self):
        with pytest.raises(ValidationError, match="Price is required"):
            validate_all(
                symbol="BTCUSDT",
                side="SELL",
                order_type="STOP_LIMIT",
                quantity=0.001,
                stop_price=76000.0,
            )
