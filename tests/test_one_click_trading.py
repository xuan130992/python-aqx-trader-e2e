"""Requirement 2: market orders with One-Click Trading enabled."""

from collections.abc import Generator

import pytest

from aqx.assertions import assert_record
from aqx.data import market_order
from aqx.models import Side
from aqx.pages.trade_page import TradePage


@pytest.fixture
def one_click_enabled(trade_page: TradePage) -> Generator[None, None, None]:
    if not trade_page.header.find_one_click_trading():
        pytest.skip(
            "One-Click Trading is not offered on this account, "
            'see "Known limitations" in the README'
        )
    trade_page.header.toggle_one_click_trading()
    trade_page.page.keyboard.press("Escape")
    yield
    # The switch is an account setting; leave it off for the other tests.
    trade_page.goto()
    trade_page.header.find_one_click_trading()
    trade_page.header.toggle_one_click_trading()


@pytest.mark.usefixtures("one_click_enabled")
@pytest.mark.parametrize("side", list(Side), ids=lambda side: side.value)
def test_places_market_order_without_confirmation(trade_page: TradePage, side: Side) -> None:
    order = market_order(side)

    placed = trade_page.place_order(order, one_click=True)

    assert_record(
        trade_page.positions.record(placed.order_no),
        {
            "Symbol": order.symbol,
            "Type": side.value,
            "Volume": order.volume,
            "Stop Loss": placed.protection.stop_loss,
            "Take Profit": placed.protection.take_profit,
        },
    )
