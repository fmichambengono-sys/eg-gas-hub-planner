"""Smoke test for the installed package."""

from importlib import import_module


def test_import_eghub() -> None:
    """Verify that the installed package can be imported."""
    assert import_module("eghub").__name__ == "eghub"
