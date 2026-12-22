"""Requirements 6 and 7: notifications, history and consistency between records."""

import re

import pytest
from playwright.sync_api import expect

from aqx.assertions import assert_record
from aqx.data import market_order
from aqx.numbers import parse_number
from aqx.pages.trade_page import TradePage


def test_shows_notification_for_new_position(trade_page: TradePage) -> None:
    order = market_order()
    order_no = trade_page.place_order(order).order_no

    trade_page.header.open_notifications()

    notification = trade_page.header.notification("Position Created", order_no)
    expect(notification).to_contain_text(order.symbol)
    expect(notification).to_contain_text(f"{order.volume:g} volume(s)")


@pytest.mark.smoke
def test_order_stays_consistent_from_open_to_closed(trade_page: TradePage) -> None:
    order = market_order()
    placed = trade_page.place_order(order)
    order_no = placed.order_no
    expected: dict[str, str | float] = {
        "Symbol": order.symbol,
        "Type": order.side.value,
        "Volume": order.volume,
        "Entry Price": parse_number(trade_page.positions.record(order_no)["Entry Price"]),
        "Stop Loss": placed.protection.stop_loss,
        "Take Profit": placed.protection.take_profit,
    }

    trade_page.orders_and_deals.open()
    assert_record(trade_page.orders_and_deals.record(order_no), {**expected, "State": "FILLED"})

    trade_page.positions.open()
    trade_page.positions.close(order_no)
    expect(trade_page.positions.row(order_no)).to_have_count(0)

    trade_page.positions_history.open()
    history = trade_page.positions_history.record(order_no)
    assert_record(history, expected)
    assert re.match(r"\d{4}-\d{2}-\d{2}", history["Close Date"])
    assert parse_number(history["Close Price"]) > 0
