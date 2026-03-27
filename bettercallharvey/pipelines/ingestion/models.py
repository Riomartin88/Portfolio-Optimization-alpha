from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class MarketBar(BaseModel):
    symbol: str = Field(min_length=1)
    timestamp: datetime
    open: float = Field(ge=0.0)
    high: float = Field(ge=0.0)
    low: float = Field(ge=0.0)
    close: float = Field(ge=0.0)
    volume: float = Field(ge=0.0)
    source: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_ohlc(self) -> "MarketBar":
        if self.high < self.low:
            raise ValueError("high must be >= low")
        if not (self.low <= self.open <= self.high):
            raise ValueError("open must be between low and high")
        if not (self.low <= self.close <= self.high):
            raise ValueError("close must be between low and high")
        return self


class MacroPoint(BaseModel):
    series_id: str = Field(min_length=1)
    timestamp: date
    value: float
    source: str = Field(min_length=1)


class IngestionConfig(BaseModel):
    start_date: date
    end_date: date
    symbols: list[str] = Field(min_length=1)
    macro_series: list[str] = Field(default_factory=list)
    market_provider: Literal["stooq", "csv"] = "stooq"
    macro_provider: Literal["fred"] = "fred"
    output_dir: str = "data/raw"
    csv_root_dir: str | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "IngestionConfig":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        if self.market_provider == "csv" and not self.csv_root_dir:
            raise ValueError("csv_root_dir is required when market_provider='csv'")
        return self

