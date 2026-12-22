"""Shared behaviour of the four record tables below the chart."""

import re

from playwright.sync_api import Locator, Page, expect

from aqx.assertions import Record
from aqx.waiting import wait_until


class DataTable:
    """Cells are looked up by column title, because columns differ between tabs and users can
    hide or reorder them."""

    def __init__(self, page: Page, tab_name: str) -> None:
        self._page = page
        self._tab = page.get_by_text(re.compile(tab_name))
        # The chart is also drawn inside a <table>, hence the filter.
        self._table = page.get_by_role("table").filter(has_text="Order No.")

    def open(self) -> None:
        self._tab.click()
        expect(self._table).to_be_visible()

    def row(self, order_no: str) -> Locator:
        return self._table.get_by_role("row").filter(
            has=self._page.get_by_text(order_no, exact=True)
        )

    @staticmethod
    def _cells(row: Locator) -> list[str]:
        return [text.strip() for text in row.locator("th, td").all_inner_texts()]

    def _columns(self) -> list[str]:
        return self._cells(self._table.get_by_role("row").first)

    def _cell(self, order_no: str, column: str) -> Locator:
        columns = self._columns()
        assert column in columns, f'Column "{column}" is not shown in this table'
        return self.row(order_no).first.locator("th, td").nth(columns.index(column))

    def record(self, order_no: str) -> Record:
        row = self.row(order_no).first
        expect(row, f"order {order_no} should be listed").to_be_visible()
        return dict(zip(self._columns(), self._cells(row), strict=False))

    def order_numbers(self) -> list[str]:
        columns = self._columns()
        if "Order No." not in columns:
            return []  # The table is being redrawn; callers poll.
        index = columns.index("Order No.")
        rows = [self._cells(row) for row in self._table.get_by_role("row").all()[1:]]
        return [cells[index] for cells in rows if len(cells) > index and cells[index].isdigit()]


class LiveTable(DataTable):
    """Open Positions and Pending Orders: the tab title carries a counter."""

    def expect_count(self, count: int) -> None:
        expect(self._tab).to_have_text(re.compile(rf"\({count}\)$"))

    def snapshot(self) -> list[str]:
        """Numbers of all listed orders, once the table has caught up with the tab counter."""
        self.open()

        def read() -> tuple[bool, list[str]] | None:
            counter = re.search(r"\((\d+)\)", self._tab.inner_text())
            numbers = self.order_numbers()
            return (True, numbers) if counter and int(counter[1]) == len(numbers) else None

        result = wait_until(self._page, read, "the table should match the tab counter")
        assert result is not None
        return result[1]

    def wait_for_new_order(self, known: list[str]) -> str:
        order_no = wait_until(
            self._page,
            lambda: next((no for no in self.order_numbers() if no not in known), None),
            "the new order should be listed (is the market open?)",
            timeout=20,
        )
        assert order_no is not None
        return order_no

    def _click_action(self, order_no: str, column: str) -> None:
        self._cell(order_no, column).get_by_role("button").click()

    def _choose_bulk_action(self, menu: str, option: str) -> None:
        self._page.get_by_text(menu, exact=True).click()
        self._page.get_by_text(option, exact=True).click()
