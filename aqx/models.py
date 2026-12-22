"""Data passed between tests and page objects."""

from dataclasses import dataclass
from enum import Enum


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    MARKET = "Market"
    LIMIT = "Limit"
    STOP = "Stop"
    STOP_LIMIT = "Stop Limit"


class Expiry(str, Enum):
    GOOD_TILL_CANCELED = "Good Till Canceled"
    GOOD_TILL_DAY = "Good Till Day"
    SPECIFIED_DATE = "Specified Date"
    SPECIFIED_DATE_TIME = "Specified Date and Time"

    @property
    def needs_date(self) -> bool:
        return self in (Expiry.SPECIFIED_DATE, Expiry.SPECIFIED_DATE_TIME)


@dataclass(frozen=True)
class MarketOrder:
    symbol: str
    side: Side
    volume: float
    stop_loss_points: int | None = None
    take_profit_points: int | None = None


@dataclass(frozen=True)
class PendingOrder:
    type: OrderType
    symbol: str
    side: Side
    volume: float
    price: float
    """Entry price for Limit and Stop, trigger price for Stop Limit."""
    expiry: Expiry
    stop_limit_price: float | None = None
    """Limit price used once a Stop Limit order is triggered."""
    stop_loss_points: int | None = None
    take_profit_points: int | None = None
    expiry_date: str | None = None
    """Required for the two "Specified" expiries, as YYYY-MM-DD."""


Order = MarketOrder | PendingOrder


@dataclass(frozen=True)
class Quote:
    bid: float
    ask: float
    point: float
    """Price value of one point, e.g. 0.0001."""


@dataclass(frozen=True)
class Protection:
    stop_loss: float
    take_profit: float


@dataclass(frozen=True)
class PlacedOrder:
    order_no: str
    protection: Protection
    """Stop loss and take profit prices shown in the form when the order was sent."""
