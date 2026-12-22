"""Requirement 3: pending orders, their types and expiry options."""

import pytest
from playwright.sync_api import expect

from aqx.assertions import assert_record, same_number
from aqx.data import ENTRY_DISTANCE_POINTS, PENDING_CASES, pending_order
from aqx.models import Expiry, OrderType, Side
from aqx.numbers import round_to_point
from aqx.pages.trade_page import TradePage
from aqx.waiting import wait_until


@pytest.mark.parametrize(
    ("side", "order_type", "expiry"),
    PENDING_CASES,
    ids=[f"{side.value} {kind.value} - {expiry.value}" for side, kind, expiry in PENDING_CASES],
)
def test_places_pending_order(
    trade_page: TradePage, side: Side, order_type: OrderType, expiry: Expiry
) -> None:
    quote = trade_page.order_form.quote()
    order = pending_order(quote, trade_page.server_date(), side, order_type, expiry)

    placed = trade_page.place_order(order)

    record = trade_page.pending_orders.record(placed.order_no)
    assert_record(
        record,
        {
            "Symbol": order.symbol,
            "Type": f"{side.value} {order_type.value}",
            "Volume": order.volume,
            "Price": order.price,
            "Stop Loss": placed.protection.stop_loss,
            "Take Profit": placed.protection.take_profit,
            "Expiry": expiry.value,
        },
    )
    if order.expiry_date:
        assert order.expiry_date in record["Expiry Date"]


def test_modifies_pending_order(trade_page: TradePage) -> None:
    quote = trade_page.order_form.quote()
    order = pending_order(quote, trade_page.server_date())
    order_no = trade_page.place_order(order).order_no
    distance = ENTRY_DISTANCE_POINTS * quote.point
    price = round_to_point(order.price - 50 * quote.point, quote.point)
    stop_loss = round_to_point(price - distance, quote.point)
    take_profit = round_to_point(price + distance, quote.point)

    trade_page.pending_orders.modify(order_no, price, stop_loss, take_profit, quote.point)

    def is_updated() -> bool:
        record = trade_page.pending_orders.record(order_no)
        return (
            same_number(record["Price"], price)
            and same_number(record["Stop Loss"], stop_loss)
            and same_number(record["Take Profit"], take_profit)
        )

    wait_until(trade_page.page, is_updated, "the pending order should show the new prices")


def test_deletes_pending_order(trade_page: TradePage) -> None:
    order = pending_order(trade_page.order_form.quote(), trade_page.server_date())
    order_no = trade_page.place_order(order).order_no

    trade_page.pending_orders.delete(order_no)

    expect(trade_page.pending_orders.row(order_no)).to_have_count(0)
