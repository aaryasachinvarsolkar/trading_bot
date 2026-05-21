"""
Unit tests for bot/orders.py

All Binance API calls are mocked — no network connection or real
credentials are needed. Tests cover:
  - Successful MARKET and LIMIT order placement
  - Response parsing (all fields mapped correctly)
  - Error handling: BinanceOrderException, BinanceAPIException,
    ConnectionError, Timeout, and generic Exception
"""

from unittest.mock import MagicMock, patch

import pytest
from binance.exceptions import BinanceAPIException, BinanceOrderException
from requests.exceptions import ConnectionError, Timeout

from bot.exceptions import OrderPlacementError
from bot.orders import place_limit_order, place_market_order


# ── Shared fixtures ────────────────────────────────────────────────────────────

def _mock_client():
    """Return a MagicMock that mimics a Binance Client."""
    return MagicMock()


def _raw_market_response():
    """Simulated raw Binance Spot API response for a MARKET order."""
    return {
        "orderId": 3158563407,
        "clientOrderId": "x-HFZ3T2nh3abc123",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "MARKET",
        "status": "FILLED",
        "price": "0.00000000",
        "cummulativeQuoteQty": "58432.10000",  # Spot field used as avg_price
        "origQty": "0.001",
        "executedQty": "0.001",
        "timeInForce": "GTC",
        "transactTime": 1723714982421,
    }


def _raw_limit_response():
    """Simulated raw Binance Spot API response for a LIMIT order."""
    return {
        "orderId": 3158601122,
        "clientOrderId": "x-HFZ3T2nh5def456",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "LIMIT",
        "status": "NEW",
        "price": "50000",
        "cummulativeQuoteQty": "0.00000000",  # Spot field used as avg_price
        "origQty": "0.001",
        "executedQty": "0",
        "timeInForce": "GTC",
        "transactTime": 1723715505812,
    }


# ── place_market_order ─────────────────────────────────────────────────────────

class TestPlaceMarketOrder:
    def test_returns_parsed_response(self):
        client = _mock_client()
        client.create_order.return_value = _raw_market_response()

        result = place_market_order(client, "BTCUSDT", "BUY", 0.001)

        assert result["order_id"] == 3158563407
        assert result["status"] == "FILLED"
        assert result["symbol"] == "BTCUSDT"
        assert result["side"] == "BUY"
        assert result["type"] == "MARKET"
        assert result["executed_qty"] == "0.001"
        assert result["avg_price"] == "58432.10000"

    def test_calls_create_order_with_correct_args(self):
        client = _mock_client()
        client.create_order.return_value = _raw_market_response()

        place_market_order(client, "ETHUSDT", "SELL", 0.01)

        client.create_order.assert_called_once_with(
            symbol="ETHUSDT",
            side="SELL",
            type="MARKET",
            quantity=0.01,
        )

    def test_binance_order_exception_raises_order_placement_error(self):
        client = _mock_client()
        exc = BinanceOrderException(-2010, "Account has insufficient balance")
        client.create_order.side_effect = exc

        with pytest.raises(OrderPlacementError, match="Order rejected"):
            place_market_order(client, "BTCUSDT", "BUY", 0.001)

    def test_binance_api_exception_raises_order_placement_error(self):
        client = _mock_client()
        mock_response = MagicMock()
        mock_response.status_code = 400
        exc = BinanceAPIException(mock_response, 400, '{"code": -1121, "msg": "Invalid symbol"}')
        client.create_order.side_effect = exc

        with pytest.raises(OrderPlacementError, match="Binance API error"):
            place_market_order(client, "INVALID", "BUY", 0.001)

    def test_connection_error_raises_order_placement_error(self):
        client = _mock_client()
        client.create_order.side_effect = ConnectionError("Connection refused")

        with pytest.raises(OrderPlacementError, match="Network error"):
            place_market_order(client, "BTCUSDT", "BUY", 0.001)

    def test_timeout_raises_order_placement_error(self):
        client = _mock_client()
        client.create_order.side_effect = Timeout("Request timed out")

        with pytest.raises(OrderPlacementError, match="Network error"):
            place_market_order(client, "BTCUSDT", "BUY", 0.001)

    def test_unexpected_exception_raises_order_placement_error(self):
        client = _mock_client()
        client.create_order.side_effect = RuntimeError("Something went wrong")

        with pytest.raises(OrderPlacementError, match="Unexpected error"):
            place_market_order(client, "BTCUSDT", "BUY", 0.001)


# ── place_limit_order ──────────────────────────────────────────────────────────

class TestPlaceLimitOrder:
    def test_returns_parsed_response(self):
        client = _mock_client()
        client.create_order.return_value = _raw_limit_response()

        result = place_limit_order(client, "BTCUSDT", "BUY", 0.001, 50000.0)

        assert result["order_id"] == 3158601122
        assert result["status"] == "NEW"
        assert result["symbol"] == "BTCUSDT"
        assert result["side"] == "BUY"
        assert result["type"] == "LIMIT"
        assert result["price"] == "50000"
        assert result["executed_qty"] == "0"

    def test_calls_create_order_with_correct_args(self):
        client = _mock_client()
        client.create_order.return_value = _raw_limit_response()

        place_limit_order(client, "BTCUSDT", "SELL", 0.001, 70000.0)

        client.create_order.assert_called_once_with(
            symbol="BTCUSDT",
            side="SELL",
            type="LIMIT",
            quantity=0.001,
            price=70000.0,
            timeInForce="GTC",
        )

    def test_custom_time_in_force(self):
        client = _mock_client()
        client.create_order.return_value = _raw_limit_response()

        place_limit_order(client, "BTCUSDT", "BUY", 0.001, 50000.0, time_in_force="IOC")

        _, kwargs = client.create_order.call_args
        assert kwargs["timeInForce"] == "IOC"

    def test_binance_order_exception_raises_order_placement_error(self):
        client = _mock_client()
        exc = BinanceOrderException(-1102, "Mandatory parameter price was not sent")
        client.create_order.side_effect = exc

        with pytest.raises(OrderPlacementError, match="Order rejected"):
            place_limit_order(client, "BTCUSDT", "BUY", 0.001, 50000.0)

    def test_binance_api_exception_raises_order_placement_error(self):
        client = _mock_client()
        mock_response = MagicMock()
        mock_response.status_code = 400
        exc = BinanceAPIException(mock_response, 400, '{"code": -1121, "msg": "Invalid symbol"}')
        client.create_order.side_effect = exc

        with pytest.raises(OrderPlacementError, match="Binance API error"):
            place_limit_order(client, "INVALID", "BUY", 0.001, 50000.0)

    def test_connection_error_raises_order_placement_error(self):
        client = _mock_client()
        client.create_order.side_effect = ConnectionError("No route to host")

        with pytest.raises(OrderPlacementError, match="Network error"):
            place_limit_order(client, "BTCUSDT", "BUY", 0.001, 50000.0)

    def test_timeout_raises_order_placement_error(self):
        client = _mock_client()
        client.create_order.side_effect = Timeout("Read timed out")

        with pytest.raises(OrderPlacementError, match="Network error"):
            place_limit_order(client, "BTCUSDT", "BUY", 0.001, 50000.0)

    def test_unexpected_exception_raises_order_placement_error(self):
        client = _mock_client()
        client.create_order.side_effect = ValueError("Malformed response")

        with pytest.raises(OrderPlacementError, match="Unexpected error"):
            place_limit_order(client, "BTCUSDT", "BUY", 0.001, 50000.0)


# ── place_stop_limit_order ─────────────────────────────────────────────────────

def _raw_stop_limit_response():
    """Simulated raw Binance Spot API response for a STOP_LOSS_LIMIT order."""
    return {
        "orderId": 5868100,
        "clientOrderId": "x-stoptest123",
        "symbol": "BTCUSDT",
        "side": "SELL",
        "type": "STOP_LOSS_LIMIT",
        "status": "NEW",
        "price": "75000.00000000",
        "stopPrice": "76000.00000000",
        "cummulativeQuoteQty": "0.00000000",
        "origQty": "0.001",
        "executedQty": "0",
        "timeInForce": "GTC",
        "transactTime": 1779370600000,
    }


class TestPlaceStopLimitOrder:
    from bot.orders import place_stop_limit_order

    def test_returns_parsed_response(self):
        from bot.orders import place_stop_limit_order
        client = _mock_client()
        client.create_order.return_value = _raw_stop_limit_response()

        result = place_stop_limit_order(client, "BTCUSDT", "SELL", 0.001, 75000.0, 76000.0)

        assert result["order_id"] == 5868100
        assert result["status"] == "NEW"
        assert result["type"] == "STOP_LOSS_LIMIT"
        assert result["side"] == "SELL"

    def test_calls_create_order_with_correct_args(self):
        from bot.orders import place_stop_limit_order
        client = _mock_client()
        client.create_order.return_value = _raw_stop_limit_response()

        place_stop_limit_order(client, "BTCUSDT", "SELL", 0.001, 75000.0, 76000.0)

        client.create_order.assert_called_once_with(
            symbol="BTCUSDT",
            side="SELL",
            type="STOP_LOSS_LIMIT",
            quantity=0.001,
            price=75000.0,
            stopPrice=76000.0,
            timeInForce="GTC",
        )

    def test_binance_api_exception_raises_order_placement_error(self):
        from bot.orders import place_stop_limit_order
        client = _mock_client()
        mock_response = MagicMock()
        mock_response.status_code = 400
        exc = BinanceAPIException(mock_response, 400, '{"code": -1121, "msg": "Invalid symbol"}')
        client.create_order.side_effect = exc

        with pytest.raises(OrderPlacementError, match="Binance API error"):
            place_stop_limit_order(client, "INVALID", "SELL", 0.001, 75000.0, 76000.0)

    def test_network_error_raises_order_placement_error(self):
        from bot.orders import place_stop_limit_order
        client = _mock_client()
        client.create_order.side_effect = Timeout("timed out")

        with pytest.raises(OrderPlacementError, match="Network error"):
            place_stop_limit_order(client, "BTCUSDT", "SELL", 0.001, 75000.0, 76000.0)
