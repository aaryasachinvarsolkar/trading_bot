"""
Integration tests for bot/cli.py

Tests the full CLI workflow end-to-end by mocking the Binance client
and order functions. No network calls are made. Uses sys.exit() capture
to verify success/failure exit codes.
"""

from unittest.mock import MagicMock, patch

import pytest

from bot.cli import run_cli
from bot.exceptions import ClientInitializationError, OrderPlacementError


# ── Helpers ────────────────────────────────────────────────────────────────────

def _market_response():
    return {
        "order_id": 999001,
        "client_order_id": "testid_market",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "MARKET",
        "status": "FILLED",
        "price": "0",
        "avg_price": "58000.00",
        "orig_qty": "0.001",
        "executed_qty": "0.001",
        "time_in_force": "GTC",
        "update_time": 1723714982421,
    }


def _limit_response():
    return {
        "order_id": 999002,
        "client_order_id": "testid_limit",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "LIMIT",
        "status": "NEW",
        "price": "50000",
        "avg_price": "0",
        "orig_qty": "0.001",
        "executed_qty": "0",
        "time_in_force": "GTC",
        "update_time": 1723715505812,
    }


# ── Validation failures (no client or order calls needed) ─────────────────────

class TestCLIValidationErrors:
    def test_empty_symbol_exits_1(self):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "", "--side", "BUY", "--type", "MARKET", "--quantity", "0.001"])
        assert exc_info.value.code == 1

    def test_invalid_quantity_exits_1(self):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "MARKET", "--quantity", "-1"])
        assert exc_info.value.code == 1

    def test_limit_missing_price_exits_1(self):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "LIMIT", "--quantity", "0.001"])
        assert exc_info.value.code == 1

    def test_limit_zero_price_exits_1(self):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "LIMIT", "--quantity", "0.001", "--price", "0"])
        assert exc_info.value.code == 1


# ── Client failure ─────────────────────────────────────────────────────────────

class TestCLIClientError:
    @patch("bot.cli.create_client", side_effect=ClientInitializationError("No credentials"))
    def test_client_init_failure_exits_1(self, mock_create):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "MARKET", "--quantity", "0.001"])
        assert exc_info.value.code == 1


# ── Successful MARKET order ────────────────────────────────────────────────────

class TestCLIMarketOrder:
    @patch("bot.cli.place_market_order", return_value=_market_response())
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_market_buy_exits_0(self, mock_client, mock_order):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "MARKET", "--quantity", "0.001"])
        assert exc_info.value.code == 0

    @patch("bot.cli.place_market_order", return_value=_market_response())
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_market_sell_exits_0(self, mock_client, mock_order):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "SELL", "--type", "MARKET", "--quantity", "0.001"])
        assert exc_info.value.code == 0

    @patch("bot.cli.place_market_order", return_value=_market_response())
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_market_order_calls_place_market_order(self, mock_client, mock_order):
        with pytest.raises(SystemExit):
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "MARKET", "--quantity", "0.001"])
        mock_order.assert_called_once()

    @patch("bot.cli.place_market_order", side_effect=OrderPlacementError("Binance rejected"))
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_market_order_failure_exits_1(self, mock_client, mock_order):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "MARKET", "--quantity", "0.001"])
        assert exc_info.value.code == 1


# ── Successful LIMIT order ─────────────────────────────────────────────────────

class TestCLILimitOrder:
    @patch("bot.cli.place_limit_order", return_value=_limit_response())
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_limit_buy_exits_0(self, mock_client, mock_order):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "LIMIT", "--quantity", "0.001", "--price", "50000"])
        assert exc_info.value.code == 0

    @patch("bot.cli.place_limit_order", return_value=_limit_response())
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_limit_sell_exits_0(self, mock_client, mock_order):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "SELL", "--type", "LIMIT", "--quantity", "0.001", "--price", "70000"])
        assert exc_info.value.code == 0

    @patch("bot.cli.place_limit_order", return_value=_limit_response())
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_limit_order_calls_place_limit_order(self, mock_client, mock_order):
        with pytest.raises(SystemExit):
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "LIMIT", "--quantity", "0.001", "--price", "50000"])
        mock_order.assert_called_once()

    @patch("bot.cli.place_limit_order", side_effect=OrderPlacementError("Price filter fail"))
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_limit_order_failure_exits_1(self, mock_client, mock_order):
        with pytest.raises(SystemExit) as exc_info:
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "LIMIT", "--quantity", "0.001", "--price", "50000"])
        assert exc_info.value.code == 1


# ── Output content checks ──────────────────────────────────────────────────────

class TestCLIOutput:
    @patch("bot.cli.place_market_order", return_value=_market_response())
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_success_output_contains_order_id(self, mock_client, mock_order, capsys):
        with pytest.raises(SystemExit):
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "MARKET", "--quantity", "0.001"])
        captured = capsys.readouterr()
        assert "999001" in captured.out

    @patch("bot.cli.place_market_order", return_value=_market_response())
    @patch("bot.cli.create_client", return_value=MagicMock())
    def test_success_output_contains_symbol(self, mock_client, mock_order, capsys):
        with pytest.raises(SystemExit):
            run_cli(["--symbol", "BTCUSDT", "--side", "BUY", "--type", "MARKET", "--quantity", "0.001"])
        captured = capsys.readouterr()
        assert "BTCUSDT" in captured.out
