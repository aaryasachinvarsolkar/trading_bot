"""
CLI interface for the Binance Futures Testnet Trading Bot.

Parses command-line arguments, validates inputs, selects the correct
order function, prints formatted output, and handles all errors.

Usage examples:
    python main.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.001
    python main.py --symbol BTCUSDT --side SELL --type LIMIT  --quantity 0.001 --price 50000
"""

import argparse
import sys
from typing import Optional

from bot.client import create_client
from bot.exceptions import (
    ClientInitializationError,
    OrderPlacementError,
    ValidationError,
)
from bot.logging_config import logger
from bot.orders import place_limit_order, place_market_order, place_stop_limit_order
from bot.utils import (
    format_order_response,
    format_order_summary,
    print_error,
    print_info,
    print_success,
)
from bot.validators import validate_all


# ── Argument parser setup ──────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """
    Construct and return the CLI argument parser.

    Returns:
        argparse.ArgumentParser: Configured parser with all required flags.
    """
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description=(
            "Binance Futures Testnet Trading Bot — place MARKET and LIMIT orders "
            "on the USDT-M Futures Testnet via the command line."
        ),
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=(
            "Examples:\n"
            "  Market BUY  : python main.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.001\n"
            "  Market SELL : python main.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001\n"
            "  Limit  BUY  : python main.py --symbol BTCUSDT --side BUY  --type LIMIT  --quantity 0.001 --price 50000\n"
            "  Limit  SELL : python main.py --symbol BTCUSDT --side SELL --type LIMIT  --quantity 0.001 --price 70000\n"
        ),
    )

    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        metavar="SYMBOL",
        help="Trading pair symbol, e.g. BTCUSDT, ETHUSDT",
    )
    parser.add_argument(
        "--side",
        type=str,
        required=True,
        metavar="SIDE",
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order direction: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        type=str,
        required=True,
        metavar="TYPE",
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
        help="Order type: MARKET, LIMIT, or STOP_LIMIT",
    )
    parser.add_argument(
        "--quantity",
        type=float,
        required=True,
        metavar="QUANTITY",
        help="Number of units (contracts) to trade, e.g. 0.001",
    )
    parser.add_argument(
        "--price",
        type=float,
        required=False,
        default=None,
        metavar="PRICE",
        help="Limit price in quote currency (required for LIMIT and STOP_LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        dest="stop_price",
        type=float,
        required=False,
        default=None,
        metavar="STOP_PRICE",
        help="Trigger price (required for STOP_LIMIT orders) — order activates when market hits this price",
    )

    return parser


# ── Main CLI entry point ───────────────────────────────────────────────────────

def run_cli(argv: Optional[list[str]] = None) -> None:
    """
    Parse CLI arguments, validate inputs, place the order, and display results.

    Args:
        argv: Optional list of argument strings (useful for testing).
              Defaults to sys.argv[1:] when None.

    Exits:
        sys.exit(1) on validation, client, or order errors.
        sys.exit(0) on success.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    logger.info(
        "CLI invoked | symbol=%s side=%s type=%s quantity=%s price=%s stop_price=%s",
        args.symbol,
        args.side,
        args.order_type,
        args.quantity,
        args.price,
        args.stop_price,
    )

    # ── Step 1: Validate all inputs ────────────────────────────────────────────
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        print_error(f"Validation Error: {exc.message}")
        logger.error("Validation error: %s", exc.message)
        sys.exit(1)

    # ── Step 2: Print order request summary ────────────────────────────────────
    print(
        format_order_summary(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
            stop_price=params["stop_price"],
        )
    )

    # ── Step 3: Initialise the Binance client ──────────────────────────────────
    try:
        print_info("Connecting to Binance Futures Testnet...")
        client = create_client()
        print_info("Connection established.\n")
    except ClientInitializationError as exc:
        print_error(f"Client Error: {exc.message}")
        sys.exit(1)

    # ── Step 4: Place the order ────────────────────────────────────────────────
    try:
        if params["order_type"] == "MARKET":
            response = place_market_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
            )
        elif params["order_type"] == "LIMIT":
            response = place_limit_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                price=params["price"],
            )
        else:  # STOP_LIMIT
            response = place_stop_limit_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                price=params["price"],
                stop_price=params["stop_price"],
            )

    except OrderPlacementError as exc:
        print_error(f"Order Failed: {exc.message}")
        sys.exit(1)

    # ── Step 5: Display order response and success message ─────────────────────
    print(format_order_response(response))
    print_success("Order placed successfully!")

    logger.info("Order workflow completed successfully for symbol=%s", params["symbol"])
    sys.exit(0)
