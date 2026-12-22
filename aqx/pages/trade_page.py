import re
from collections.abc import Generator
from contextlib import contextmanager

from playwright.sync_api import Locator, Page, Response, expect

from aqx.components.data_table import DataTable
from aqx.components.header import Header
from aqx.components.order_form import OrderForm
from aqx.components.pending_orders_table import PendingOrdersTable
from aqx.components.positions_table import PositionsTable
from aqx.confirmation import assert_order_confirmation
from aqx.models import MarketOrder, Order, PlacedOrder


class TradePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.header = Header(page)
        self.order_form = OrderForm(page)
        self.positions = PositionsTable(page)
        self.pending_orders = PendingOrdersTable(page)
        self.positions_history = DataTable(page, r"^Positions History$")
        self.orders_and_deals = DataTable(page, r"^Orders & Deals$")

    def goto(self) -> None:
        self.page.goto("/web/trade")
        # Safety net: these tests place orders, so refuse to run on anything but a demo account.
        expect(self.page.get_by_text("DEMO", exact=True).first).to_be_visible()
        expect(self.order_form.submit_button).to_be_visible()

    def _selected_symbol(self, symbol: str) -> Locator:
        """Symbol above the chart: one of the few texts right before the "Last Price" caption."""
        return self.page.locator(
            'xpath=//*[normalize-space(text())="Last Price"]'
            "/preceding::*[text()[normalize-space()]][position()<=3]"
            f'[normalize-space()="{symbol}"]'
        )

    def select_symbol(self, symbol: str) -> None:
        if self._selected_symbol(symbol).count() > 0:
            return
        self.page.get_by_placeholder("Symbol / Name").fill(symbol)
        self.page.get_by_text(symbol, exact=True).first.click()
        expect(self._selected_symbol(symbol)).to_be_visible()

    def server_date(self) -> str:
        """YYYY-MM-DD, taken from "Server Time : 2026-12-22 14:41:22"."""
        text = self.page.get_by_text(re.compile(r"^Server Time")).inner_text()
        match = re.search(r"\d{4}-\d{2}-\d{2}", text)
        assert match, f'Cannot read the server date from "{text}"'
        return match.group()

    @contextmanager
    def _wait_for_tables_refresh(self) -> Generator[None, None, None]:
        """Runs the enclosed action and waits until the tables have been reloaded after it.

        After an order the app reloads the tables twice, and the second reload resets any edit or
        close dialog that is already open. That reload always ends with the positions request
        followed by the pending orders request.
        """
        positions_loaded = False

        def is_last_response(response: Response) -> bool:
            nonlocal positions_loaded
            if re.search(r"/order/v1(\?|$)", response.url):
                positions_loaded = True
                return False
            return positions_loaded and bool(re.search(r"/order/v1/pending(\?|$)", response.url))

        with self.page.expect_response(is_last_response):
            yield

    def place_order(self, order: Order, one_click: bool = False) -> PlacedOrder:
        """Places an order and returns its number once it is listed.

        With One-Click Trading no confirmation dialog may appear; otherwise its content is
        checked before confirming.
        """
        table = self.positions if isinstance(order, MarketOrder) else self.pending_orders
        known = table.snapshot()

        self.select_symbol(order.symbol)
        self.order_form.fill(order)
        protection = self.order_form.protection()

        confirmation = self.order_form.confirmation
        if not one_click:
            self.order_form.submit()
            expect(confirmation.root).to_be_visible()
            assert_order_confirmation(confirmation, order, protection)
        with self._wait_for_tables_refresh():
            if one_click:
                self.order_form.submit()
            else:
                confirmation.submit("Confirm")
        order_no = table.wait_for_new_order(known)
        if one_click:
            expect(confirmation.root).to_be_hidden()
        return PlacedOrder(order_no, protection)
