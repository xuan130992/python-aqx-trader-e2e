"""The "Pending Orders" table and its dialogs."""

from typing import Literal

from playwright.sync_api import Page

from aqx.components.data_table import LiveTable
from aqx.components.dialogs import Dialog
from aqx.numbers import format_price

BulkDelete = Literal["All Orders", "Limit Orders", "Stop Orders"]


class PendingOrdersTable(LiveTable):
    def __init__(self, page: Page) -> None:
        super().__init__(page, r"^Pending Orders \(\d+\)$")
        self.edit_dialog = Dialog(page, "Edit Order")
        self._edit_confirmation = Dialog(page, "Order Confirmation")
        self._delete_dialog = Dialog(page, "Confirm To Delete Order")
        self._bulk_confirmation = Dialog(page, "Bulk Delete")

    def modify(
        self, order_no: str, price: float, stop_loss: float, take_profit: float, point: float
    ) -> None:
        self._click_action(order_no, "Edit")
        fields = self.edit_dialog.fields
        fields.fill(fields.input("Price"), format_price(price, point))
        fields.fill(fields.protection_price("Stop Loss"), format_price(stop_loss, point))
        fields.fill(fields.protection_price("Take Profit"), format_price(take_profit, point))
        self.edit_dialog.submit("Confirm", self._edit_confirmation)

    def delete(self, order_no: str) -> None:
        self._click_action(order_no, "Delete")
        self._delete_dialog.submit("Confirm")

    def bulk_delete(self, option: BulkDelete) -> None:
        self._choose_bulk_action("Bulk Delete", option)
        self._bulk_confirmation.submit("Confirm")
