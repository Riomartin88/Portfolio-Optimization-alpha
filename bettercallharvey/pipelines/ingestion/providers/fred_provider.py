from __future__ import annotations

import csv
from datetime import date, datetime
from io import StringIO
from urllib.request import urlopen

from pipelines.ingestion.models import MacroPoint
from pipelines.ingestion.providers.base import MacroDataProvider


class FredMacroDataProvider(MacroDataProvider):
    """Downloads macro time series from FRED CSV endpoint."""

    BASE_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"

    def fetch_macro_series(
        self,
        series_id: str,
        start_date: date,
        end_date: date,
    ) -> list[MacroPoint]:
        url = self.BASE_URL.format(series_id=series_id)
        with urlopen(url, timeout=20) as response:  # noqa: S310
            payload = response.read().decode("utf-8")

        reader = csv.DictReader(StringIO(payload))
        points: list[MacroPoint] = []
        for row in reader:
            date_value = row.get("DATE")
            raw_value = row.get(series_id) or row.get("VALUE")
            if not date_value or raw_value in (None, ".", ""):
                continue

            ts = datetime.strptime(date_value, "%Y-%m-%d").date()
            if ts < start_date or ts > end_date:
                continue
            points.append(
                MacroPoint(
                    series_id=series_id,
                    timestamp=ts,
                    value=float(raw_value),
                    source="fred",
                )
            )
        return points

