from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from pipelines.ingestion.models import MacroPoint, MarketBar


class MarketDataProvider(ABC):
    @abstractmethod
    def fetch_market_bars(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        interval: str = "1d",
    ) -> list[MarketBar]:
        raise NotImplementedError


class MacroDataProvider(ABC):
    @abstractmethod
    def fetch_macro_series(
        self,
        series_id: str,
        start_date: date,
        end_date: date,
    ) -> list[MacroPoint]:
        raise NotImplementedError

