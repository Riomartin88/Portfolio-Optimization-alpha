from __future__ import annotations

import argparse
import csv
import json
from datetime import date
from pathlib import Path

from pipelines.ingestion.models import IngestionConfig, MacroPoint, MarketBar
from pipelines.ingestion.providers.base import MacroDataProvider, MarketDataProvider
from pipelines.ingestion.providers.csv_provider import CSVMarketDataProvider
from pipelines.ingestion.providers.fred_provider import FredMacroDataProvider
from pipelines.ingestion.providers.stooq_provider import StooqMarketDataProvider
from pipelines.ingestion.validators import validate_macro_points, validate_market_bars


def build_market_provider(config: IngestionConfig) -> MarketDataProvider:
    if config.market_provider == "stooq":
        return StooqMarketDataProvider()
    if config.market_provider == "csv":
        return CSVMarketDataProvider(config.csv_root_dir or "")
    raise ValueError(f"Unsupported market_provider: {config.market_provider}")

def build_macro_provider(config: IngestionConfig) -> MacroDataProvider:
    if config.macro_provider == "fred":
        return FredMacroDataProvider()
    raise ValueError(f"Unsupported macro_provider: {config.macro_provider}")


def run_ingestion(config: IngestionConfig) -> dict[str, object]:
    market_provider = build_market_provider(config)
    macro_provider = build_macro_provider(config)

    market_output: dict[str, list[MarketBar]] = {}
    for symbol in config.symbols:
        bars = market_provider.fetch_market_bars(
            symbol=symbol,
            start_date=config.start_date,
            end_date=config.end_date,
            interval="1d",
        )
        market_output[symbol.upper()] = validate_market_bars(bars, expected_symbol=symbol)

    macro_output: dict[str, list[MacroPoint]] = {}
    for series_id in config.macro_series:
        points = macro_provider.fetch_macro_series(
            series_id=series_id,
            start_date=config.start_date,
            end_date=config.end_date,
        )
        macro_output[series_id] = validate_macro_points(points, series_id=series_id)

    output_dir = Path(config.output_dir)
    market_files = write_market_output(output_dir, market_output)
    macro_files = write_macro_output(output_dir, macro_output)

    return {
        "start_date": config.start_date.isoformat(),
        "end_date": config.end_date.isoformat(),
        "market_provider": config.market_provider,
        "macro_provider": config.macro_provider,
        "market_rows": sum(len(rows) for rows in market_output.values()),
        "macro_rows": sum(len(rows) for rows in macro_output.values()),
        "market_files": market_files,
        "macro_files": macro_files,
    }


def write_market_output(output_dir: Path, market_output: dict[str, list[MarketBar]]) -> list[str]:
    market_dir = output_dir / "market"
    market_dir.mkdir(parents=True, exist_ok=True)
    written_files: list[str] = []

    for symbol, rows in market_output.items():
        file_path = market_dir / f"{symbol.lower()}.csv"
        with file_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["symbol", "timestamp", "open", "high", "low", "close", "volume", "source"],
            )
            writer.writeheader()
            for row in rows:
                writer.writerow(
                    {
                        "symbol": row.symbol,
                        "timestamp": row.timestamp.isoformat(),
                        "open": row.open,
                        "high": row.high,
                        "low": row.low,
                        "close": row.close,
                        "volume": row.volume,
                        "source": row.source,
                    }
                )
        written_files.append(str(file_path))
    return written_files


def write_macro_output(output_dir: Path, macro_output: dict[str, list[MacroPoint]]) -> list[str]:
    macro_dir = output_dir / "macro"
    macro_dir.mkdir(parents=True, exist_ok=True)
    written_files: list[str] = []

    for series_id, points in macro_output.items():
        file_path = macro_dir / f"{series_id.lower()}.csv"
        with file_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["series_id", "timestamp", "value", "source"])
            writer.writeheader()
            for point in points:
                writer.writerow(
                    {
                        "series_id": point.series_id,
                        "timestamp": point.timestamp.isoformat(),
                        "value": point.value,
                        "source": point.source,
                    }
                )
        written_files.append(str(file_path))
    return written_files


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run market + macro ingestion")
    parser.add_argument("--start-date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--end-date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--symbols", required=True, help="Comma separated symbols (e.g. AAPL,MSFT)")
    parser.add_argument("--macro-series", default="", help="Comma separated FRED series ids")
    parser.add_argument("--market-provider", default="stooq", choices=["stooq", "csv"])
    parser.add_argument("--macro-provider", default="fred", choices=["fred"])
    parser.add_argument("--output-dir", default="data/raw")
    parser.add_argument("--csv-root-dir", default=None)
    return parser.parse_args()


def build_config_from_args(args: argparse.Namespace) -> IngestionConfig:
    symbols = [item.strip().upper() for item in args.symbols.split(",") if item.strip()]
    macro_series = [item.strip().upper() for item in args.macro_series.split(",") if item.strip()]
    return IngestionConfig(
        start_date=date.fromisoformat(args.start_date),
        end_date=date.fromisoformat(args.end_date),
        symbols=symbols,
        macro_series=macro_series,
        market_provider=args.market_provider,
        macro_provider=args.macro_provider,
        output_dir=args.output_dir,
        csv_root_dir=args.csv_root_dir,
    )


def main() -> None:
    args = parse_args()
    config = build_config_from_args(args)
    summary = run_ingestion(config)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
