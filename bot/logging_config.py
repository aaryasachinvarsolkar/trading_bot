"""
Logging configuration for the Binance Futures Trading Bot.

Sets up file and console logging with structured format:
    timestamp - level - message
"""

import logging
import os
from logging.handlers import RotatingFileHandler

# ── Constants ──────────────────────────────────────────────────────────────────
LOG_DIR: str = "logs"
LOG_FILE: str = os.path.join(LOG_DIR, "trading.log")
LOG_FORMAT: str = "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"
MAX_BYTES: int = 5 * 1024 * 1024   # 5 MB per log file
BACKUP_COUNT: int = 3              # Keep 3 rotated backups


def setup_logging(level: int = logging.DEBUG) -> logging.Logger:
    """
    Configure and return the root logger for the trading bot.

    Creates the logs/ directory if it doesn't exist, attaches a
    rotating file handler (saves to logs/trading.log) and a console
    handler (INFO and above only).

    Args:
        level: Minimum logging level for the file handler.
               Defaults to logging.DEBUG.

    Returns:
        logging.Logger: Configured logger instance named 'trading_bot'.
    """
    # Ensure the logs directory exists
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(level)

    # Avoid adding duplicate handlers if called multiple times
    if logger.handlers:
        return logger

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    # ── File handler (rotating, DEBUG+) ────────────────────────────────────────
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=MAX_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # ── Console handler (INFO+) ────────────────────────────────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# Module-level logger — import this in other modules
logger: logging.Logger = setup_logging()
