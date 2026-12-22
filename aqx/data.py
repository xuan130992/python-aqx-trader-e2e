"""Order builders and test cases."""

from aqx.config import settings
from aqx.market import next_weekday, pending_prices
from aqx.models import Expiry, MarketOrder, OrderType, PendingOrder, Quote, Side

# Far enough from the market that nothing triggers during a test run.
PROTECTION_POINTS = 300
ENTRY_DISTANCE_POINTS = 400

# Every order type on both sides and every expiry option, without the full 24-case matrix.
PENDING_CASES = [
    (Side.BUY, OrderType.LIMIT, Expiry.GOOD_TILL_CANCELED),
    (Side.SELL, OrderType.LIMIT, Expiry.GOOD_TILL_DAY),
    (Side.BUY, OrderType.STOP, Expiry.SPECIFIED_DATE),
    (Side.SELL, OrderType.STOP, Expiry.SPECIFIED_DATE_TIME),
    (Side.BUY, OrderType.STOP_LIMIT, Expiry.GOOD_TILL_CANCELED),
    (Side.SELL, OrderType.STOP_LIMIT, Expiry.GOOD_TILL_DAY),
]


def market_order(side: Side = Side.BUY) -> MarketOrder:
    return MarketOrder(
        symbol=settings.symbol,
        side=side,
        volume=settings.volume,
        stop_loss_points=PROTECTION_POINTS,
        take_profit_points=PROTECTION_POINTS,
    )


def pending_order(
    quote: Quote,
    server_date: str,
    side: Side = Side.BUY,
    order_type: OrderType = OrderType.LIMIT,
    expiry: Expiry = Expiry.GOOD_TILL_CANCELED,
) -> PendingOrder:
    price, stop_limit_price = pending_prices(order_type, side, quote, ENTRY_DISTANCE_POINTS)
    return PendingOrder(
        type=order_type,
        symbol=settings.symbol,
        side=side,
        volume=settings.volume,
        price=price,
        stop_limit_price=stop_limit_price,
        stop_loss_points=PROTECTION_POINTS,
        take_profit_points=PROTECTION_POINTS,
        expiry=expiry,
        expiry_date=next_weekday(server_date) if expiry.needs_date else None,
    )
