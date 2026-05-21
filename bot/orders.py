"""
Order placement functions for the Binance Spot Testnet Trading Bot.

Provides:
    - place_market_order()
    - place_limit_order()
    - place_stop_limit_order()

Both functions accept an authenticated Binance Client, execute the
appropriate API call, log the full request/response cycle, and return
a normalised response dictionary for display.

NOTE: Uses client.create_order() for Binance Spot Testnet
      (https://testnet.binance.vision) which is accessible in India.
"""

import json
from typing import Any

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from requests.exceptions import ConnectionError, Timeout

from bot.exceptions import OrderPlacementError
from bot.logging_config import logger

# ── Type alias for the normalised response ─────────────────────────────────────
OrderResponse = dict[str, Any]


def _parse_response(raw: dict) -> OrderResponse:
    """
    Convert the raw Binance API response into a clean, flat dictionary.

    Args:
        raw: Raw response dict from the python-binance order call.

    Returns:
        Normalised OrderResponse dictionary with human-friendly keys.
    """
    return {
        "order_id":        raw.get("orderId"),
        "client_order_id": raw.get("clientOrderId"),
        "symbol":          raw.get("symbol"),
        "side":            raw.get("side"),
        "type":            raw.get("type"),
        "status":          raw.get("status"),
        "price":           raw.get("price"),
        "avg_price":       raw.get("cummulativeQuoteQty"),  # Spot uses this field
        "orig_qty":        raw.get("origQty"),
        "executed_qty":    raw.get("executedQty"),
        "time_in_force":   raw.get("timeInForce"),
        "update_time":     raw.get("transactTime"),
    }


def place_market_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
) -> OrderResponse:
    """
    Place a MARKET order on the Binance Spot Testnet.

    Args:
        client:   Authenticated Binance Client (configured for spot testnet).
        symbol:   Trading pair, e.g. 'BTCUSDT'.
        side:     'BUY' or 'SELL'.
        quantity: Number of units to trade.

    Returns:
        OrderResponse: Normalised dict containing order details.

    Raises:
        OrderPlacementError: On Binance API rejection, network failure,
                             or any unexpected error.
    """
    request_payload = {
        "symbol":   symbol,
        "side":     side,
        "type":     "MARKET",
        "quantity": quantity,
    }

    logger.info("Placing MARKET order | Request: %s", json.dumps(request_payload))

    try:
        # Spot Testnet uses create_order (not futures_create_order)
        raw_response: dict = client.create_order(**request_payload)

        logger.info(
            "MARKET order placed successfully | Response: %s",
            json.dumps(raw_response),
        )

        return _parse_response(raw_response)

    except BinanceOrderException as exc:
        msg = f"Order rejected by Binance: [Code {exc.code}] {exc.message}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc

    except BinanceAPIException as exc:
        msg = f"Binance API error: [Code {exc.status_code}] {exc.message}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc

    except (ConnectionError, Timeout) as exc:
        msg = f"Network error while placing MARKET order: {exc}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc

    except Exception as exc:
        msg = f"Unexpected error while placing MARKET order: {exc}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc


def place_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> OrderResponse:
    """
    Place a LIMIT order on the Binance Spot Testnet.

    Args:
        client:         Authenticated Binance Client (configured for spot testnet).
        symbol:         Trading pair, e.g. 'BTCUSDT'.
        side:           'BUY' or 'SELL'.
        quantity:       Number of units to trade.
        price:          Desired limit price in quote currency.
        time_in_force:  Order lifetime policy. Defaults to 'GTC'
                        (Good Till Cancelled). Options: GTC, IOC, FOK.

    Returns:
        OrderResponse: Normalised dict containing order details.

    Raises:
        OrderPlacementError: On Binance API rejection, network failure,
                             or any unexpected error.
    """
    request_payload = {
        "symbol":      symbol,
        "side":        side,
        "type":        "LIMIT",
        "quantity":    quantity,
        "price":       price,
        "timeInForce": time_in_force,
    }

    logger.info("Placing LIMIT order | Request: %s", json.dumps(request_payload))

    try:
        # Spot Testnet uses create_order (not futures_create_order)
        raw_response: dict = client.create_order(**request_payload)

        logger.info(
            "LIMIT order placed successfully | Response: %s",
            json.dumps(raw_response),
        )

        return _parse_response(raw_response)

    except BinanceOrderException as exc:
        msg = f"Order rejected by Binance: [Code {exc.code}] {exc.message}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc

    except BinanceAPIException as exc:
        msg = f"Binance API error: [Code {exc.status_code}] {exc.message}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc

    except (ConnectionError, Timeout) as exc:
        msg = f"Network error while placing LIMIT order: {exc}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc

    except Exception as exc:
        msg = f"Unexpected error while placing LIMIT order: {exc}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc


def place_stop_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
    time_in_force: str = "GTC",
) -> OrderResponse:
    """
    Place a STOP_LOSS_LIMIT order on the Binance Spot Testnet.

    The order sits inactive until the market reaches `stop_price`, at which
    point it becomes a live LIMIT order at `price`.

    Args:
        client:         Authenticated Binance Client.
        symbol:         Trading pair, e.g. 'BTCUSDT'.
        side:           'BUY' or 'SELL'.
        quantity:       Number of units to trade.
        price:          Limit price — the price the order executes at once triggered.
        stop_price:     Trigger price — when the market hits this, the limit order activates.
        time_in_force:  Defaults to 'GTC'.

    Returns:
        OrderResponse: Normalised dict containing order details.

    Raises:
        OrderPlacementError: On API rejection, network failure, or unexpected error.
    """
    request_payload = {
        "symbol":      symbol,
        "side":        side,
        "type":        "STOP_LOSS_LIMIT",
        "quantity":    quantity,
        "price":       price,
        "stopPrice":   stop_price,
        "timeInForce": time_in_force,
    }

    logger.info("Placing STOP_LIMIT order | Request: %s", json.dumps(request_payload))

    try:
        raw_response: dict = client.create_order(**request_payload)

        logger.info(
            "STOP_LIMIT order placed successfully | Response: %s",
            json.dumps(raw_response),
        )

        return _parse_response(raw_response)

    except BinanceOrderException as exc:
        msg = f"Order rejected by Binance: [Code {exc.code}] {exc.message}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc

    except BinanceAPIException as exc:
        msg = f"Binance API error: [Code {exc.status_code}] {exc.message}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc

    except (ConnectionError, Timeout) as exc:
        msg = f"Network error while placing STOP_LIMIT order: {exc}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc

    except Exception as exc:
        msg = f"Unexpected error while placing STOP_LIMIT order: {exc}"
        logger.error(msg)
        raise OrderPlacementError(msg) from exc
