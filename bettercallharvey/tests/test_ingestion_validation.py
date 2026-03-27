from datetime import date, datetime, timezone

import pytest

from pipelines.ingestion.models import MacroPoint, MarketBar
from pipelines.ingestion.validators import validate_macro_points, validate_market_bars


def test_validate_market_bars_rejects_duplicates() -> None:
    records = [
        MarketBar(
            symbol="AAPL",
            timestamp=datetime(2026, 1, 2, tzinfo=timezone.utc),
            open=100.0,
            high=102.0,
            low=99.5,
            close=101.0,
            volume=1_000_000,
            source="test",
        ),
        MarketBar(
            symbol="AAPL",
            timestamp=datetime(2026, 1, 2, tzinfo=timezone.utc),
            open=101.0,
            high=103.0,
            low=100.0,
            close=102.0,
            volume=900_000,
            source="test",
        ),
    ]

    with pytest.raises(ValueError, match="Duplicate market bar"):
        validate_market_bars(records, expected_symbol="AAPL")


def test_validate_macro_points_returns_sorted_points() -> None:
    points = [
        MacroPoint(series_id="CPIAUCSL", timestamp=date(2026, 2, 1), value=319.0, source="test"),
        MacroPoint(series_id="CPIAUCSL", timestamp=date(2026, 1, 1), value=318.1, source="test"),
    ]
    sorted_points = validate_macro_points(points, series_id="CPIAUCSL")
    assert [p.timestamp for p in sorted_points] == [date(2026, 1, 1), date(2026, 2, 1)]

