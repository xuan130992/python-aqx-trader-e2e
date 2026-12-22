"""Requirement 5: bulk close and bulk delete.

These act on everything in the account, so they need a demo account used only for tests.
"""

from playwright.sync_api import expect

from aqx.data import market_order, pending_order
from aqx.models import OrderType, Side
from aqx.pages.trade_page import TradePage


def test_closes_all_positions(trade_page: TradePage) -> None:
    for side in Side:
        trade_page.place_order(market_order(side))

    trade_page.positions.bulk_close("All Positions")

    trade_page.positions.expect_count(0)


def test_deletes_limit_orders_then_all_orders(trade_page: TradePage) -> None:
    quote, today = trade_page.order_form.quote(), trade_page.server_date()
    limit = trade_page.place_order(pending_order(quote, today, order_type=OrderType.LIMIT))
    stop = trade_page.place_order(pending_order(quote, today, order_type=OrderType.STOP))

    trade_page.pending_orders.bulk_delete("Limit Orders")
    expect(trade_page.pending_orders.row(limit.order_no)).to_have_count(0)
    expect(trade_page.pending_orders.row(stop.order_no)).to_be_visible()

    trade_page.pending_orders.bulk_delete("All Orders")
    trade_page.pending_orders.expect_count(0)
