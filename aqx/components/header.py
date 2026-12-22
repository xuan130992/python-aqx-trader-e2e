"""Page header: notifications and settings."""

import re

from playwright.sync_api import Locator, Page, expect

# The gear and bell icons have no role, name or text, so they are clicked by their fixed
# distance from the right edge (measured at 1024 and 1600 px wide). If the app gains accessible
# names or test ids, replace these offsets with a normal locator.
ICON_Y = 20
BELL_FROM_RIGHT = 26
GEAR_FROM_RIGHT = 82


class Header:
    def __init__(self, page: Page) -> None:
        self._page = page
        self._notifications_title = page.get_by_text("Notifications", exact=True)
        self._settings_item = page.get_by_text("Market Display Settings", exact=True)
        self._one_click_label = page.get_by_text(
            re.compile(r"^one[- ]click trading$", re.IGNORECASE)
        ).first

    def _click_icon(self, from_right: int) -> None:
        viewport = self._page.viewport_size
        assert viewport, "A fixed viewport is required to reach the header icons"
        self._page.mouse.click(viewport["width"] - from_right, ICON_Y)

    def open_notifications(self) -> None:
        if not self._notifications_title.is_visible():
            self._click_icon(BELL_FROM_RIGHT)
        expect(self._notifications_title).to_be_visible()

    def notification(self, title: str, order_no: str) -> Locator:
        """Innermost block that holds both the title and the order number."""
        return (
            self._page.locator("div")
            .filter(has_text=title)
            .filter(has_text=f"Order No. {order_no}")
            .last
        )

    def find_one_click_trading(self) -> bool:
        """Looks for the switch on the page, then in the settings menu."""
        if self._one_click_label.is_visible():
            return True
        self._click_icon(GEAR_FROM_RIGHT)
        expect(self._settings_item).to_be_visible()
        return self._one_click_label.is_visible()

    def toggle_one_click_trading(self) -> None:
        self._one_click_label.locator(
            'xpath=following::*[@role="switch" or self::input or self::button][1]'
        ).click()
