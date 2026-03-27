from __future__ import annotations

import csv
from datetime import date, datetime, timezone
from io import StringIO
from urllib.request import urlopen

from pipelines.ingestion.models import MarketBar
from pipelines.ingestion.providers.base import MarketDataProvider


class StooqMarketDataProvider(MarketDataProvider):
    """Downloads daily bars from Stooq public CSV endpoint."""

    BASE_URL = "https://stooq.com/q/d/l/?s={symbol}&i=d"

    def fetch_market_bars(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        interval: str = "1d",
    ) -> list[MarketBar]:
        if interval != "1d":
            raise ValueError("StooqMarketDataProvider currently supports interval='1d' only")

        normalized_symbol = self._normalize_symbol(symbol)
        url = self.BASE_URL.format(symbol=normalized_symbol)
        with urlopen(url, timeout=20) as response:  # noqa: S310
            payload = response.read().decode("utf-8")

        reader = csv.DictReader(StringIO(payload))
        records: list[MarketBar] = []
        for row in reader:
            if not row.get("Date"):
                continue
            ts_date = datetime.strptime(row["Date"], "%Y-%m-%d").date()
            if ts_date < start_date or ts_date > end_date:
                continue

            timestamp = datetime.combine(ts_date, datetime.min.time(), tzinfo=timezone.utc)
            records.append(
                MarketBar(
                    symbol=symbol.upper(),
                    timestamp=timestamp,
                    open=float(row["Open"]),
                    high=float(row["High"]),
                    low=float(row["Low"]),
                    close=float(row["Close"]),
                    volume=float(row.get("Volume", 0.0) or 0.0),
                    source="stooq",
                )
            )
        return records

    @staticmethod
    def _normalize_symbol(symbol: str) -> str:
        symbol = symbol.strip().lower()
        if "." not in symbol:
            return f"{symbol}.us"
        return symbol

