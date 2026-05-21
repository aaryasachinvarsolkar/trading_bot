"""
Utility helpers for the Binance Futures Trading Bot.

Provides formatted terminal output functions so every module
can produce consistent, professional-looking messages without
duplicating formatting logic.
"""

from typing import Optional


# ── ANSI colour codes (fall back gracefully on terminals that don't support them)
_GREEN = "\033[92m"
_RED = "\033[91m"
_CYAN = "\033[96m"
_YELLOW = "\033[93m"
_RESET = "\033[0m"
_BOLD = "\033[1m"

_DIVIDER = "=" * 50


def _header(title: str) -> str:
    """Return a centred section header string."""
    return f"\n{_DIVIDER}\n{_BOLD}{title}{_RESET}\n{'-' * len(title)}\n"


def format_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> str:
    """
    Build a human-readable summary of the order *request* parameters.

    Args:
        symbol:     Trading pair, e.g. 'BTCUSDT'.
        side:       'BUY' or 'SELL'.
        order_type: 'MARKET' or 'LIMIT'.
        quantity:   Number of units.
        price:      Limit price (only relevant for LIMIT orders).

    Returns:
        Formatted multi-line string ready to print to the terminal.
    """
    lines = [
        _header("ORDER REQUEST SUMMARY"),
        f"  Symbol      : {_CYAN}{symbol}{_RESET}",
        f"  Side        : {_CYAN}{side}{_RESET}",
        f"  Order Type  : {_CYAN}{order_type}{_RESET}",
        f"  Quantity    : {_CYAN}{quantity}{_RESET}",
    ]
    if price is not None:
        lines.append(f"  Price       : {_CYAN}{price}{_RESET}")
    if stop_price is not None:
        lines.append(f"  Stop Price  : {_CYAN}{stop_price}{_RESET}")
    lines.append(f"\n{_DIVIDER}")
    return "\n".join(lines)


def format_order_response(response: dict) -> str:
    """
    Build a human-readable summary of the Binance API order response.

    Args:
        response: Dictionary returned by place_market_order() or
                  place_limit_order(), containing at minimum the
                  keys: order_id, status, executed_qty.

    Returns:
        Formatted multi-line string ready to print to the terminal.
    """
    lines = [
        _header("ORDER RESPONSE"),
        f"  Order ID          : {_YELLOW}{response.get('order_id', 'N/A')}{_RESET}",
        f"  Status            : {_YELLOW}{response.get('status', 'N/A')}{_RESET}",
        f"  Symbol            : {_YELLOW}{response.get('symbol', 'N/A')}{_RESET}",
        f"  Side              : {_YELLOW}{response.get('side', 'N/A')}{_RESET}",
        f"  Type              : {_YELLOW}{response.get('type', 'N/A')}{_RESET}",
        f"  Executed Qty      : {_YELLOW}{response.get('executed_qty', 'N/A')}{_RESET}",
        f"  Average Price     : {_YELLOW}{response.get('avg_price', 'N/A')}{_RESET}",
        f"  Client Order ID   : {_YELLOW}{response.get('client_order_id', 'N/A')}{_RESET}",
        f"\n{_DIVIDER}",
    ]
    return "\n".join(lines)


def print_success(message: str = "Order placed successfully!") -> None:
    """
    Print a green SUCCESS message to stdout.

    Args:
        message: The success text to display.
    """
    print(f"\n{_GREEN}{_BOLD}✔  SUCCESS:{_RESET} {_GREEN}{message}{_RESET}\n")


def print_error(message: str) -> None:
    """
    Print a red ERROR message to stdout.

    Args:
        message: The error text to display.
    """
    print(f"\n{_RED}{_BOLD}✘  ERROR:{_RESET} {_RED}{message}{_RESET}\n")


def print_info(message: str) -> None:
    """
    Print a cyan informational message to stdout.

    Args:
        message: The informational text to display.
    """
    print(f"{_CYAN}ℹ  {message}{_RESET}")
