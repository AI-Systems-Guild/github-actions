import pytest

from guild_example import greeting


def test_greeting_trims_name() -> None:
    assert greeting(" Guild ") == "Hello, Guild!"


def test_greeting_rejects_blank_name() -> None:
    with pytest.raises(ValueError, match="name must not be empty"):
        greeting("  ")
