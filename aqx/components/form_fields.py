"""Field helpers for the order form and the edit/close dialogs."""

from typing import Literal

from playwright.sync_api import Locator, expect

ProtectionKind = Literal["Stop Loss", "Take Profit"]


class FormFields:
    """Finds a field as "the first input after this caption".

    The app does not link its labels to its inputs (no <label for>, no aria-label), so
    get_by_label() finds nothing. This is how a user reads the form, and it does not depend on
    CSS classes or nesting.
    """

    def __init__(self, scope: Locator) -> None:
        self._scope = scope

    def _after(self, caption: str, step: str) -> Locator:
        return self._scope.locator(
            f'xpath=(.//*[normalize-space(text())="{caption}"])[1]/following::{step}'
        )

    def input(self, caption: str, position: int = 1) -> Locator:
        return self._after(caption, f"input[@placeholder][{position}]")

    # "Stop Loss" and "Take Profit" are headings, each followed by a price and a points input.
    def protection_price(self, kind: ProtectionKind) -> Locator:
        return self.input(kind, 1)

    def protection_points(self, kind: ProtectionKind) -> Locator:
        return self.input(kind, 2)

    def fill(self, field: Locator, value: float | str) -> None:
        field.fill(str(value))
        # Leaving the field makes the app recalculate the linked price/points field.
        field.press("Tab")

    def select(self, caption: str, option: str) -> None:
        control = self._after(caption, '*[normalize-space()!=""][1]')
        if control.inner_text().strip() == option:
            return
        control.click()
        # The current value and the list entry share the same text; the list comes last.
        self._scope.get_by_text(option, exact=True).last.click()
        expect(control).to_have_text(option)
