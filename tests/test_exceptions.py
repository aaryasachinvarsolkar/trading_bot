"""
Unit tests for bot/exceptions.py

Verifies that custom exceptions carry the correct message, are
raise-able and catch-able, and form proper inheritance chains.
"""

import pytest

from bot.exceptions import (
    ClientInitializationError,
    OrderPlacementError,
    ValidationError,
)


class TestValidationError:
    def test_message_stored(self):
        exc = ValidationError("bad input")
        assert exc.message == "bad input"

    def test_str_representation(self):
        exc = ValidationError("bad input")
        assert str(exc) == "bad input"

    def test_is_exception_subclass(self):
        assert issubclass(ValidationError, Exception)

    def test_can_be_raised_and_caught(self):
        with pytest.raises(ValidationError) as exc_info:
            raise ValidationError("test error")
        assert exc_info.value.message == "test error"

    def test_caught_as_base_exception(self):
        with pytest.raises(Exception):
            raise ValidationError("caught as base")


class TestOrderPlacementError:
    def test_message_stored(self):
        exc = OrderPlacementError("order failed")
        assert exc.message == "order failed"

    def test_str_representation(self):
        exc = OrderPlacementError("order failed")
        assert str(exc) == "order failed"

    def test_is_exception_subclass(self):
        assert issubclass(OrderPlacementError, Exception)

    def test_can_be_raised_and_caught(self):
        with pytest.raises(OrderPlacementError) as exc_info:
            raise OrderPlacementError("placement fail")
        assert exc_info.value.message == "placement fail"


class TestClientInitializationError:
    def test_message_stored(self):
        exc = ClientInitializationError("no credentials")
        assert exc.message == "no credentials"

    def test_str_representation(self):
        exc = ClientInitializationError("no credentials")
        assert str(exc) == "no credentials"

    def test_is_exception_subclass(self):
        assert issubclass(ClientInitializationError, Exception)

    def test_can_be_raised_and_caught(self):
        with pytest.raises(ClientInitializationError) as exc_info:
            raise ClientInitializationError("init failed")
        assert exc_info.value.message == "init failed"


class TestExceptionDistinctness:
    """Verify that the three exceptions are truly distinct types."""

    def test_validation_not_caught_as_order_error(self):
        with pytest.raises(ValidationError):
            try:
                raise ValidationError("v")
            except OrderPlacementError:
                pass  # should not reach here

    def test_order_error_not_caught_as_validation(self):
        with pytest.raises(OrderPlacementError):
            try:
                raise OrderPlacementError("o")
            except ValidationError:
                pass  # should not reach here
