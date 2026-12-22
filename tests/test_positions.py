"""Requirement 4: view, modify, partially close and close open positions."""

import pytest
from playwright.sync_api import expect

from aqx.assertions import same_number
from aqx.config import settings
from aqx.data import market_order
from aqx.numbers import round_to_point
from aqx.pages.trade_page import TradePage
from aqx.waiting import wait_until


def test_modifies_stop_loss_and_take_profit(trade_page: TradePage) -> None:
    point = trade_page.order_form.quote().point
    placed = trade_page.place_order(market_order())
    stop_loss = round_to_point(placed.protection.stop_loss - 50 * point, point)
    take_profit = round_to_point(placed.protection.take_profit + 50 * point, point)

    trade_page.positions.modify(placed.order_no, stop_loss, take_profit, point)

    def is_updated() -> bool:
        record = trade_page.positions.record(placed.order_no)
        return same_number(record["Stop Loss"], stop_loss) and same_number(
            record["Take Profit"], take_profit
        )

    wait_until(trade_page.page, is_updated, "the position should show the new levels")


def test_partially_closes_position(trade_page: TradePage) -> None:
    order_no = trade_page.place_order(market_order()).order_no
    closed = round(settings.volume * 0.4, 2)
    remaining = round(settings.volume - closed, 2)

    trade_page.positions.close(order_no, closed)

    wait_until(
        trade_page.page,
        lambda: same_number(trade_page.positions.record(order_no)["Volume"], remaining),
        f"the remaining volume should be {remaining}",
    )


@pytest.mark.smoke
def test_fully_closes_position(trade_page: TradePage) -> None:
    order_no = trade_page.place_order(market_order()).order_no

    trade_page.positions.close(order_no)

    expect(trade_page.positions.row(order_no)).to_have_count(0)
