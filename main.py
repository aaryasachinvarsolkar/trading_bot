"""
main.py — Entry point for the Binance Futures Testnet Trading Bot.

Run this script directly to invoke the CLI:

    python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python main.py --symbol BTCUSDT --side BUY --type LIMIT  --quantity 0.001 --price 50000

See README.md for full usage instructions and environment setup.
"""

from bot.cli import run_cli

if __name__ == "__main__":
    run_cli()
