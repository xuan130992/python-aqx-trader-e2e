from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Browser, Page, expect

from aqx.config import settings
from aqx.market import is_fx_market_open
from aqx.pages.login_page import LoginPage
from aqx.pages.trade_page import TradePage

VIEWPORT = {"width": 1600, "height": 1000}

expect.set_options(timeout=15_000)


@pytest.fixture(scope="session")
def base_url() -> str:
    return settings.base_url


@pytest.fixture(scope="session")
def storage_state(
    browser: Browser, base_url: str, tmp_path_factory: pytest.TempPathFactory
) -> Path:
    """Logs in once per run. Uses its own context, so no trace records the password."""
    path = tmp_path_factory.mktemp("auth") / "user.json"
    context = browser.new_context(base_url=base_url, locale="en-US")
    page = context.new_page()
    login_page = LoginPage(page)
    login_page.goto()
    login_page.login(settings.account_id, settings.password)
    page.wait_for_url("**/web/trade**")
    expect(page.get_by_text("DEMO", exact=True).first).to_be_visible()
    context.storage_state(path=path)
    context.close()
    return path


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, Any], storage_state: Path
) -> dict[str, Any]:
    return {
        **browser_context_args,
        "storage_state": storage_state,
        "viewport": VIEWPORT,
        "locale": "en-US",
    }


@pytest.fixture(scope="session", autouse=True)
def require_open_market() -> None:
    if not settings.ignore_market_hours and not is_fx_market_open():
        pytest.skip("FX market is closed (weekend). Set IGNORE_MARKET_HOURS=true to run anyway.")


@pytest.fixture
def trade_page(page: Page) -> Generator[TradePage, None, None]:
    """Trading page, logged in and with the test symbol selected.

    Every position or pending order that appears during the test is removed afterwards, also
    when the test fails. Anything that was open before is left alone.
    """
    page.set_default_timeout(15_000)
    page.set_default_navigation_timeout(45_000)
    trade_page = TradePage(page)
    trade_page.goto()
    trade_page.select_symbol(settings.symbol)
    positions_before = trade_page.positions.snapshot()
    pending_before = trade_page.pending_orders.snapshot()

    yield trade_page

    # Reload first: the test may have stopped with a dialog or menu open.
    trade_page.goto()
    for order_no in trade_page.positions.snapshot():
        if order_no not in positions_before:
            trade_page.positions.close(order_no)
            expect(trade_page.positions.row(order_no)).to_have_count(0)
    for order_no in trade_page.pending_orders.snapshot():
        if order_no not in pending_before:
            trade_page.pending_orders.delete(order_no)
            expect(trade_page.pending_orders.row(order_no)).to_have_count(0)
