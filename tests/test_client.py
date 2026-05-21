"""
Unit tests for bot/client.py

Verifies that the client factory correctly reads credentials,
handles missing credentials, and propagates API errors — without
making any real network calls.
"""

import os
from unittest.mock import MagicMock, patch

import pytest

from bot.exceptions import ClientInitializationError


class TestCreateClient:
    @patch.dict(os.environ, {"API_KEY": "test_key", "API_SECRET": "test_secret"})
    @patch("bot.client.Client")
    def test_returns_client_instance(self, mock_client_class):
        """create_client() returns a Binance Client when credentials are present."""
        from importlib import reload
        import bot.client as client_module

        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        result = client_module.create_client()

        assert result is mock_instance

    @patch.dict(os.environ, {"API_KEY": "", "API_SECRET": "test_secret"})
    @patch("bot.client.load_dotenv")  # Prevent real .env from overriding
    def test_empty_api_key_raises(self, mock_dotenv):
        """Missing API_KEY raises ClientInitializationError."""
        import bot.client as client_module

        with pytest.raises(ClientInitializationError, match="API_KEY"):
            client_module.create_client()

    @patch.dict(os.environ, {"API_KEY": "test_key", "API_SECRET": ""})
    @patch("bot.client.load_dotenv")
    def test_empty_api_secret_raises(self, mock_dotenv):
        """Missing API_SECRET raises ClientInitializationError."""
        import bot.client as client_module

        with pytest.raises(ClientInitializationError, match="API_SECRET"):
            client_module.create_client()

    @patch.dict(os.environ, {"API_KEY": "test_key", "API_SECRET": "test_secret"})
    @patch("bot.client.Client")
    def test_spot_url_patched(self, mock_client_class):
        """The API_URL on the returned client is set to the spot testnet URL."""
        import bot.client as client_module

        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        client_module.create_client()

        assert mock_instance.API_URL == client_module.SPOT_TESTNET_URL

    @patch.dict(os.environ, {"API_KEY": "test_key", "API_SECRET": "test_secret"})
    @patch("bot.client.Client")
    def test_client_created_with_testnet_true(self, mock_client_class):
        """Client is instantiated with testnet=True."""
        import bot.client as client_module

        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        client_module.create_client()

        _, kwargs = mock_client_class.call_args
        assert kwargs.get("testnet") is True
