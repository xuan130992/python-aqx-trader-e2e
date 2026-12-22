"""Modal dialogs."""

from playwright.sync_api import Locator, Page

from aqx.components.form_fields import FormFields


class Dialog:
    def __init__(self, page: Page, title: str) -> None:
        self.root = page.get_by_role("dialog").filter(has_text=title)
        self.fields = FormFields(self.root)

    def button(self, name: str) -> Locator:
        return self.root.get_by_role("button", name=name, exact=True)

    def value(self, caption: str) -> str:
        """Value printed next to a caption, e.g. value("Stop Loss") -> "1.0193"."""
        return (
            self.root.locator(
                f'xpath=(.//*[normalize-space(text())="{caption}"])[1]'
                "/following::*[text()[normalize-space()]][1]"
            )
            .inner_text()
            .strip()
        )

    def submit(self, button_name: str, confirmation: "Dialog | None" = None) -> None:
        """Submits this dialog, and the confirmation the app shows on top of it if one is passed."""
        self.button(button_name).click()
        if confirmation:
            confirmation.submit("Confirm")
        self.root.wait_for(state="hidden")
