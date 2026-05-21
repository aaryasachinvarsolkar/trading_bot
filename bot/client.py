import os
from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv
from bot.exceptions import ClientInitializationError
from bot.logging_config import logger

SPOT_TESTNET_URL = "https://testnet.binance.vision/api"

_ENV_PATH = os.path.join(os.path.dirname(__file__), "..", ".env")


def create_client() -> Client:
    load_dotenv(dotenv_path=_ENV_PATH)

    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")

    if not api_key or not api_secret:
        msg = "API_KEY and API_SECRET must be set in the .env file."
        logger.critical(msg)
        raise ClientInitializationError(msg)

    logger.info("Initialising Binance Spot Testnet client...")

    try:
        client = Client(
            api_key=api_key,
            api_secret=api_secret,
            testnet=True,
        )
        client.API_URL = SPOT_TESTNET_URL

        logger.info("Binance Spot Testnet client initialised.")
        return client

    except BinanceAPIException as exc:
        msg = f"Binance API error during client initialisation: {exc.message}"
        logger.error(msg)
        raise ClientInitializationError(msg) from exc

    except Exception as exc:
        msg = f"Unexpected error during client initialisation: {exc}"
        logger.error(msg)
        raise ClientInitializationError(msg) from exc