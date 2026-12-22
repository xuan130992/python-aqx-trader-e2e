"""Assertions shared by several tests."""

import math

from aqx.models import Protection, Side
from aqx.numbers import parse_number

Record = dict[str, str]


def same_number(text: str, expected: float) -> bool:
    return math.isclose(parse_number(text), expected, abs_tol=5e-6)


def assert_record(record: Record, expected: dict[str, str | float]) -> None:
    """Compares the given columns of a table row and reports every mismatch at once.

    Text is compared case-insensitively, because the tables use both "BUY" and "Buy".
    """
    mismatches = []
    for column, value in expected.items():
        actual = record.get(column, "<column not shown>")
        matches = (
            actual.casefold() == value.casefold()
            if isinstance(value, str)
            else same_number(actual, value)
        )
        if not matches:
            mismatches.append(f"{column}: expected {value!r}, got {actual!r}")
    assert not mismatches, "\n".join(mismatches)


def assert_protection_around_entry(side: Side, entry: float, protection: Protection) -> None:
    """Stop loss and take profit must sit on the correct side of the entry price."""
    if side is Side.BUY:
        assert protection.stop_loss < entry < protection.take_profit
    else:
        assert protection.take_profit < entry < protection.stop_loss
