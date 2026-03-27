from datetime import date

from pipelines.ingestion.providers.csv_provider import CSVMarketDataProvider


def test_csv_market_provider_reads_and_filters_rows(tmp_path) -> None:
    csv_path = tmp_path / "aapl.csv"
    csv_path.write_text(
        "\n".join(
            [
                "timestamp,open,high,low,close,volume",
                "2026-01-01,100,105,99,104,1000",
                "2026-01-03,104,106,102,103,1100",
            ]
        ),
        encoding="utf-8",
    )

    provider = CSVMarketDataProvider(root_dir=tmp_path)
    rows = provider.fetch_market_bars(
        symbol="AAPL",
        start_date=date(2026, 1, 2),
        end_date=date(2026, 1, 31),
    )

    assert len(rows) == 1
    assert rows[0].symbol == "AAPL"
    assert rows[0].close == 103.0

