"""The "Trade" panel on the right of the trading page."""

import re

from playwright.sync_api import Locator, Page, expect

from aqx.components.dialogs import Dialog
from aqx.components.form_fields import FormFields, ProtectionKind
from aqx.models import Order, OrderType, PendingOrder, Protection, Quote, Side
from aqx.numbers import parse_number


class OrderForm:
    def __init__(self, page: Page) -> None:
        self._page = page
        self.submit_button = page.get_by_role(
            "button", name=re.compile(r"^place (buy|sell) order$", re.IGNORECASE)
        )
        # Innermost container that holds both the fields and the submit button.
        self._root = (
            page.locator("div").filter(has=self.submit_button).filter(has_text="Order Type").last
        )
        self._fields = FormFields(self._root)
        self.confirmation = Dialog(page, "Order Confirmation")

    def _side_button(self, side: Side) -> Locator:
        """The BUY/SELL switch, which also shows the live price, e.g. "BUY 1.0695"."""
        name = re.compile(rf"^{side.value}\s*[\d.,]+$", re.IGNORECASE)
        return self._page.get_by_role("button", name=name)

    def quote(self) -> Quote:
        point_text = self._root.get_by_text(re.compile(r"^One point equals")).inner_text()
        return Quote(
            ask=parse_number(self._side_button(Side.BUY).inner_text()),
            bid=parse_number(self._side_button(Side.SELL).inner_text()),
            point=parse_number(point_text),
        )

    def fill(self, order: Order) -> None:
        fields = self._fields
        pending = isinstance(order, PendingOrder)
        order_type = order.type if isinstance(order, PendingOrder) else OrderType.MARKET

        self._side_button(order.side).click()
        expect(self.submit_button).to_have_text(
            re.compile(f"place {order.side.value} order", re.IGNORECASE)
        )
        fields.select("Order Type", order_type.value)
        # Changing the type redraws the form; wait, or the redraw wipes what is typed next.
        expect(self._root.get_by_text("Expiry", exact=True)).to_be_visible(visible=pending)

        fields.fill(fields.input("Volume"), order.volume)
        if isinstance(order, PendingOrder):
            self._fill_pending_fields(order)
        if order.stop_loss_points:
            fields.fill(fields.protection_points("Stop Loss"), order.stop_loss_points)
        if order.take_profit_points:
            fields.fill(fields.protection_points("Take Profit"), order.take_profit_points)

    def _fill_pending_fields(self, order: PendingOrder) -> None:
        fields = self._fields
        fields.fill(fields.input("Price"), order.price)
        if order.stop_limit_price is not None:
            fields.fill(fields.input("Stop Limit Price"), order.stop_limit_price)
        fields.select("Expiry", order.expiry.value)
        if order.expiry_date:
            self._pick_expiry_date(order.expiry_date)

    def _pick_expiry_date(self, date: str) -> None:
        shown_date = self._root.get_by_text(re.compile(r"^\d{4}-\d{2}-\d{2}$"))
        shown_date.or_(self._root.locator('input[value*="-"]')).first.click()
        next_month = self._page.get_by_role("button", name="›")
        expect(next_month).to_be_visible()
        # Past days are disabled, so the first enabled match is always the upcoming one.
        day = self._page.locator("button:enabled").filter(
            has_text=re.compile(rf"^{int(date[-2:])}$")
        )
        if day.count() == 0:
            next_month.click()
        day.first.click()

    def protection(self) -> Protection:
        """Stop loss and take profit prices calculated by the form from the points entered."""

        def read(kind: ProtectionKind) -> float:
            return parse_number(self._fields.protection_price(kind).input_value())

        return Protection(stop_loss=read("Stop Loss"), take_profit=read("Take Profit"))

    def submit(self) -> None:
        expect(self.submit_button).to_be_enabled()
        self.submit_button.click()
