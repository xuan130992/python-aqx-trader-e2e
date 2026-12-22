"""Polling for conditions that a single Playwright locator cannot express."""

from collections.abc import Callable
from time import monotonic
from typing import TypeVar

from playwright.sync_api import Page

T = TypeVar("T")


def wait_until(page: Page, check: Callable[[], T], message: str, timeout: float = 15) -> T:
    """Calls `check` until it returns a truthy value, and returns that value."""
    deadline = monotonic() + timeout
    while True:
        result = check()
        if result:
            return result
        if monotonic() > deadline:
            raise AssertionError(f"Timed out after {timeout:g}s: {message}")
        page.wait_for_timeout(250)
