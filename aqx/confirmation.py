"""Check of the order confirmation dialog."""

from playwright.sync_api import expect

from aqx.assertions import same_number
from aqx.components.dialogs import Dialog
from aqx.models import Order, Protection


def assert_order_confirmation(dialog: Dialog, order: Order, protection: Protection) -> None:
    """The confirmation dialog must repeat what was entered in the form."""
    expect(dialog.root).to_contain_text(order.symbol)
    expect(dialog.root).to_contain_text(order.side.value, ignore_case=True)
    assert same_number(dialog.value("Volume"), order.volume)
    assert same_number(dialog.value("Stop Loss"), protection.stop_loss)
    assert same_number(dialog.value("Take Profit"), protection.take_profit)
