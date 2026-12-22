"""The "Open Positions" table and its dialogs."""

from typing import Literal

from playwright.sync_api import Page, expect
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from aqx.components.data_table import LiveTable
from aqx.components.dialogs import Dialog
from aqx.numbers import format_price
from aqx.waiting import wait_until

BulkClose = Literal["All Positions", "Profitable Positions", "Loss Positions"]


class PositionsTable(LiveTable):
    def __init__(self, page: Page) -> None:
        super().__init__(page, r"^Open Positions \(\d+\)$")
        self.edit_dialog = Dialog(page, "Edit Position")
        self.close_dialog = Dialog(page, "Confirm To Close Position")
        self._edit_confirmation = Dialog(page, "Order Confirmation")
        self._bulk_confirmation = Dialog(page, "Bulk Close")

    def modify(self, order_no: str, stop_loss: float, take_profit: float, point: float) -> None:
        self._click_action(order_no, "Edit")
        fields = self.edit_dialog.fields
        fields.fill(fields.protection_price("Stop Loss"), format_price(stop_loss, point))
        fields.fill(fields.protection_price("Take Profit"), format_price(take_profit, point))
        self.edit_dialog.submit("Update Position", self._edit_confirmation)

    def close(self, order_no: str, volume: float | None = None) -> None:
        """Closes the given volume, or the whole position when no volume is passed."""
        self._click_action(order_no, "Close")
        dialog = self.close_dialog
        expect(dialog.root).to_contain_text(order_no)

        def confirm() -> bool:
            try:
                dialog.button("Max").click(timeout=1_000)
                if volume is not None:
                    dialog.fields.fill(dialog.fields.input("Volume"), volume)
                dialog.button("Confirm").click(timeout=1_000)
            except PlaywrightTimeoutError:
                return False
            return True

        # While the page is still loading data, "Max" fills in 0 and the app may clear the volume
        # again. Confirm is then disabled, so nothing has been sent and trying again is safe.
        wait_until(self._page, confirm, "the close dialog should accept the volume")
        dialog.root.wait_for(state="hidden")

    def bulk_close(self, option: BulkClose) -> None:
        self._choose_bulk_action("Bulk Close", option)
        self._bulk_confirmation.submit("Confirm")
