"""
Unit tests for bot/utils.py

Tests the output-formatting helpers: format_order_summary(),
format_order_response(), print_success(), and print_error().
No network calls or Binance client required.
"""

import pytest

from bot.utils import format_order_response, format_order_summary


class TestFormatOrderSummary:
    def test_contains_symbol(self):
        result = format_order_summary("BTCUSDT", "BUY", "MARKET", 0.001)
        assert "BTCUSDT" in result

    def test_contains_side(self):
        result = format_order_summary("BTCUSDT", "BUY", "MARKET", 0.001)
        assert "BUY" in result

    def test_contains_order_type(self):
        result = format_order_summary("BTCUSDT", "BUY", "MARKET", 0.001)
        assert "MARKET" in result

    def test_contains_quantity(self):
        result = format_order_summary("BTCUSDT", "BUY", "MARKET", 0.001)
        assert "0.001" in result

    def test_market_order_no_price_field(self):
        result = format_order_summary("BTCUSDT", "BUY", "MARKET", 0.001, price=None)
        # Price line should only appear when price is provided
        assert "Price" not in result

    def test_limit_order_shows_price(self):
        result = format_order_summary("BTCUSDT", "BUY", "LIMIT", 0.001, price=50000.0)
        assert "50000" in result
        assert "Price" in result

    def test_returns_string(self):
        result = format_order_summary("ETHUSDT", "SELL", "LIMIT", 0.5, price=3000.0)
        assert isinstance(result, str)

    def test_contains_header(self):
        result = format_order_summary("BTCUSDT", "BUY", "MARKET", 0.001)
        assert "ORDER REQUEST SUMMARY" in result


class TestFormatOrderResponse:
    def _sample_response(self, **overrides):
        base = {
            "order_id": 123456,
            "client_order_id": "abc123",
            "symbol": "BTCUSDT",
            "side": "BUY",
            "type": "MARKET",
            "status": "FILLED",
            "price": "0",
            "avg_price": "58432.10",
            "orig_qty": "0.001",
            "executed_qty": "0.001",
            "time_in_force": "GTC",
            "update_time": 1723714982421,
        }
        base.update(overrides)
        return base

    def test_contains_order_id(self):
        result = format_order_response(self._sample_response())
        assert "123456" in result

    def test_contains_status(self):
        result = format_order_response(self._sample_response())
        assert "FILLED" in result

    def test_contains_symbol(self):
        result = format_order_response(self._sample_response())
        assert "BTCUSDT" in result

    def test_contains_executed_qty(self):
        result = format_order_response(self._sample_response())
        assert "0.001" in result

    def test_contains_header(self):
        result = format_order_response(self._sample_response())
        assert "ORDER RESPONSE" in result

    def test_missing_keys_show_na(self):
        result = format_order_response({})
        assert "N/A" in result

    def test_returns_string(self):
        result = format_order_response(self._sample_response())
        assert isinstance(result, str)

    def test_limit_order_response(self):
        result = format_order_response(
            self._sample_response(status="NEW", type="LIMIT", executed_qty="0")
        )
        assert "NEW" in result
        assert "LIMIT" in result


class TestPrintHelpers:
    """Smoke-test print helpers to ensure they don't raise."""

    def test_print_success_runs(self, capsys):
        from bot.utils import print_success
        print_success("All good")
        captured = capsys.readouterr()
        assert "All good" in captured.out

    def test_print_error_runs(self, capsys):
        from bot.utils import print_error
        print_error("Something failed")
        captured = capsys.readouterr()
        assert "Something failed" in captured.out

    def test_print_info_runs(self, capsys):
        from bot.utils import print_info
        print_info("Informational message")
        captured = capsys.readouterr()
        assert "Informational message" in captured.out
