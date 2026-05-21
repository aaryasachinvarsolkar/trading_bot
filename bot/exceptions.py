"""
Custom exceptions for the Binance Futures Trading Bot.
"""


class ValidationError(Exception):
    """
    Raised when user-provided input fails validation checks.

    Examples:
        - Empty symbol
        - Invalid side (not BUY/SELL)
        - Invalid order type (not MARKET/LIMIT)
        - Non-positive quantity or price
        - Missing price for LIMIT orders
    """

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)


class OrderPlacementError(Exception):
    """
    Raised when an order fails to be placed on the Binance exchange.

    Examples:
        - Binance API rejection
        - Insufficient balance
        - Invalid symbol on exchange
        - Network timeout
    """

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)


class ClientInitializationError(Exception):
    """
    Raised when the Binance client cannot be initialized.

    Examples:
        - Missing API key or secret in .env
        - Invalid credentials
        - Connection to testnet failed
    """

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)
