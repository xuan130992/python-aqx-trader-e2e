"""Requirement 1: market orders with stop loss and take profit."""

import pytest

from aqx.assertions import assert_protection_around_entry, assert_record
from aqx.data import market_order
from aqx.models import Side
from aqx.numbers import parse_number
from aqx.pages.trade_page import TradePage


@pytest.mark.smoke
@pytest.mark.parametrize("side", list(Side), ids=lambda side: side.value)
def test_places_market_order(trade_page: TradePage, side: Side) -> None:
    order = market_order(side)

    placed = trade_page.place_order(order)

    position = trade_page.positions.record(placed.order_no)
    assert_record(
        position,
        {
            "Symbol": order.symbol,
            "Type": side.value,
            "Volume": order.volume,
            "Stop Loss": placed.protection.stop_loss,
            "Take Profit": placed.protection.take_profit,
        },
    )
    assert_protection_around_entry(side, parse_number(position["Entry Price"]), placed.protection)
