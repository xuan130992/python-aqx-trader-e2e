from playwright.sync_api import Page


class LoginPage:
    def __init__(self, page: Page) -> None:
        self._page = page

    def goto(self) -> None:
        self._page.goto("/web/login")

    def login(self, account_id: str, password: str) -> None:
        self._page.get_by_placeholder("Enter your account ID").fill(account_id)
        self._page.get_by_placeholder("Enter your password").fill(password)
        self._page.get_by_role("button", name="Log In").click()
