from __future__ import annotations

import math

from pipelines.ingestion.models import MacroPoint, MarketBar


def validate_market_bars(
    records: list[MarketBar],
    expected_symbol: str | None = None,
) -> list[MarketBar]:
    if not records:
        raise ValueError("No market bars were ingested")

    normalized_expected = expected_symbol.upper() if expected_symbol else None
    seen_keys: set[tuple[str, str]] = set()
    sorted_records = sorted(records, key=lambda x: (x.symbol, x.timestamp))

    for bar in sorted_records:
        if normalized_expected and bar.symbol.upper() != normalized_expected:
            raise ValueError(
                f"Unexpected symbol in records: expected {normalized_expected}, got {bar.symbol}"
            )

        key = (bar.symbol, bar.timestamp.isoformat())
        if key in seen_keys:
            raise ValueError(f"Duplicate market bar found for {bar.symbol} at {bar.timestamp}")
        seen_keys.add(key)

        if not all(math.isfinite(value) for value in (bar.open, bar.high, bar.low, bar.close)):
            raise ValueError(f"Non-finite OHLC values found for {bar.symbol} at {bar.timestamp}")

        if bar.volume < 0.0 or not math.isfinite(bar.volume):
            raise ValueError(f"Invalid volume found for {bar.symbol} at {bar.timestamp}")

    return sorted_records


def validate_macro_points(points: list[MacroPoint], series_id: str) -> list[MacroPoint]:
    if not points:
        raise ValueError(f"No macro points were ingested for series '{series_id}'")

    seen_dates: set[str] = set()
    sorted_points = sorted(points, key=lambda x: x.timestamp)

    for point in sorted_points:
        if point.series_id != series_id:
            raise ValueError(
                f"Unexpected series in macro points: expected {series_id}, got {point.series_id}"
            )
        key = point.timestamp.isoformat()
        if key in seen_dates:
            raise ValueError(f"Duplicate macro point found for {series_id} on {point.timestamp}")
        seen_dates.add(key)
        if not math.isfinite(point.value):
            raise ValueError(f"Non-finite macro value found for {series_id} on {point.timestamp}")

    return sorted_points

