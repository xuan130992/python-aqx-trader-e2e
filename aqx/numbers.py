"""Number parsing and rounding."""

import math
import re
from decimal import Decimal


def parse_number(text: str) -> float:
    """First number in a UI string such as "10,000" or "0.1 / 0"; NaN for "--"."""
    match = re.search(r"-?\d+(\.\d+)?", text.replace(",", ""))
    return float(match.group()) if match else math.nan


def format_price(price: float, point: float) -> str:
    """Price as typed into a field, with as many decimals as the instrument uses."""
    decimals = max(0, -int(Decimal(str(point)).normalize().as_tuple().exponent))
    return f"{price:.{decimals}f}"


def round_to_point(price: float, point: float) -> float:
    return float(format_price(price, point))
