"""Trading hours and price rules."""

from datetime import date, datetime, timedelta, timezone

from aqx.models import OrderType, Quote, Side
from aqx.numbers import round_to_point

SATURDAY, SUNDAY, FRIDAY = 5, 6, 4


def is_fx_market_open(now: datetime | None = None) -> bool:
    """Rough FX week: Sunday 22:00 UTC to Friday 21:00 UTC. Holidays are not covered."""
    now = now or datetime.now(timezone.utc)
    if now.weekday() == SATURDAY:
        return False
    if now.weekday() == SUNDAY:
        return now.hour >= 22
    if now.weekday() == FRIDAY:
        return now.hour < 21
    return True


def pending_prices(
    order_type: OrderType, side: Side, quote: Quote, distance_points: int
) -> tuple[float, float | None]:
    """Price and stop limit price that the broker accepts but that will not fill soon.

    Limit is better than the market (buy below, sell above), Stop is worse (buy above, sell
    below), and Stop Limit triggers like Stop, then uses a limit price better than the trigger.
    """
    distance = distance_points * quote.point
    up = 1 if side is Side.BUY else -1
    market = quote.ask if side is Side.BUY else quote.bid
    direction = -up if order_type is OrderType.LIMIT else up
    price = round_to_point(market + direction * distance, quote.point)
    if order_type is not OrderType.STOP_LIMIT:
        return price, None
    return price, round_to_point(price - up * distance / 2, quote.point)


def next_weekday(day: str) -> str:
    """Next Monday-to-Friday date after the given YYYY-MM-DD date."""
    following = date.fromisoformat(day) + timedelta(days=1)
    while following.weekday() in (SATURDAY, SUNDAY):
        following += timedelta(days=1)
    return following.isoformat()
