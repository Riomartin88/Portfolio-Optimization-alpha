from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from pipelines.ingestion.models import MarketBar
from pipelines.ingestion.providers.base import MarketDataProvider


class CSVMarketDataProvider(MarketDataProvider):
    """Reads market bars from per-symbol CSV files.

    Expected file naming pattern: <symbol>.csv
    Required columns: timestamp, open, high, low, close, volume
    Optional columns: symbol
    """

    def __init__(self, root_dir: str | Path):
        self.root_dir = Path(root_dir)

    def fetch_market_bars(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        interval: str = "1d",
    ) -> list[MarketBar]:
        if interval != "1d":
            raise ValueError("CSVMarketDataProvider currently supports interval='1d' only")

        file_path = self.root_dir / f"{symbol.lower()}.csv"
        if not file_path.exists():
            raise FileNotFoundError(f"CSV source file not found: {file_path}")

        df = pd.read_csv(file_path)
        required = {"timestamp", "open", "high", "low", "close", "volume"}
        missing = required - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns in {file_path}: {sorted(missing)}")

        if "symbol" not in df.columns:
            df["symbol"] = symbol.upper()
        else:
            df["symbol"] = df["symbol"].astype(str).str.upper()

        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
        df = df.dropna(subset=["timestamp"])
        df["date"] = df["timestamp"].dt.date
        df = df[(df["date"] >= start_date) & (df["date"] <= end_date)]

        records: list[MarketBar] = []
        for row in df.itertuples(index=False):
            records.append(
                MarketBar(
                    symbol=str(row.symbol),
                    timestamp=row.timestamp.to_pydatetime(),
                    open=float(row.open),
                    high=float(row.high),
                    low=float(row.low),
                    close=float(row.close),
                    volume=float(row.volume),
                    source=f"csv:{file_path.name}",
                )
            )
        return records

