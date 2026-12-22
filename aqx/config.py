"""Settings read from environment variables or the .env file."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env", interpolate=False)


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing {name}. Add it to .env, see \"Run\" in the README.")
    return value


@dataclass(frozen=True)
class Settings:
    base_url: str = field(
        default_factory=lambda: os.getenv("BASE_URL") or "https://aqxtrader.aquariux.com"
    )
    symbol: str = field(default_factory=lambda: os.getenv("SYMBOL") or "EURUSD")
    volume: float = field(default_factory=lambda: float(os.getenv("VOLUME") or "0.1"))
    ignore_market_hours: bool = field(
        default_factory=lambda: os.getenv("IGNORE_MARKET_HOURS", "").lower() == "true"
    )

    # Read lazily so that collecting tests works without credentials.
    @property
    def account_id(self) -> str:
        return _required("AQX_ACCOUNT_ID")

    @property
    def password(self) -> str:
        return _required("AQX_PASSWORD")


settings = Settings()
