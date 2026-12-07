"""Tests for the backend interface and registry."""

from __future__ import annotations

import pytest

from custom_components.series_picker.backends import BACKENDS, get_backend
from custom_components.series_picker.backends.base import Backend, register


class _MinimalBackend(Backend):
    """Implements only the abstract methods; not registered."""

    version = "test"

    @staticmethod
    def schema(defaults=None, *, keep_secrets=False):
        return None

    @staticmethod
    def title(config):
        return "test"

    async def validate(self) -> None:
        return None

    async def write(self, points) -> None:
        return None


def test_unique_id_defaults_to_no_check() -> None:
    """A backend without its own unique ID allows several entries."""
    assert _MinimalBackend.unique_id({"url": "http://x"}) is None


def test_register_refuses_duplicate_version() -> None:
    """A second backend for a registered version key is refused."""
    original = get_backend("v2")

    class _Duplicate(_MinimalBackend):
        version = "v2"

    with pytest.raises(ValueError, match="already registered"):
        register(_Duplicate)
    assert BACKENDS["v2"] is original
