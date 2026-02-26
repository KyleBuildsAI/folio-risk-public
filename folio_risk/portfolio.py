"""Portfolio loading and valuation."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


@dataclass
class Holding:
    """A single portfolio holding."""

    ticker: str
    shares: float
    cost_basis: float
    current_price: float = 0.0
    market_value: float = 0.0
    pnl: float = 0.0
    pnl_pct: float = 0.0
    weight: float = 0.0


@dataclass
class Portfolio:
    """Stock portfolio with valuation and historical data."""

    holdings: list[Holding] = field(default_factory=list)
    total_value: float = 0.0
    total_cost: float = 0.0
    total_pnl: float = 0.0
    total_pnl_pct: float = 0.0
    history: Optional[pd.DataFrame] = None

    @classmethod
    def from_file(cls, path: str | Path) -> "Portfolio":
        """Load holdings from a YAML or CSV file."""
        path = Path(path)
        if path.suffix in (".yaml", ".yml"):
            return cls._from_yaml(path)
        elif path.suffix == ".csv":
            return cls._from_csv(path)
        raise ValueError(f"Unsupported file format: {path.suffix}")

    @classmethod
    def _from_yaml(cls, path: Path) -> "Portfolio":
        with open(path) as f:
            data = yaml.safe_load(f)
        holdings = []
        for item in data.get("holdings", []):
            holdings.append(
                Holding(
                    ticker=item["ticker"].upper(),
                    shares=float(item["shares"]),
                    cost_basis=float(item["cost_basis"]),
                )
            )
        portfolio = cls(holdings=holdings)
        return portfolio

    @classmethod
    def _from_csv(cls, path: Path) -> "Portfolio":
        holdings = []
        with open(path) as f:
            reader = csv.DictReader(f)
            for row in reader:
                holdings.append(
                    Holding(
                        ticker=row["ticker"].upper(),
                        shares=float(row["shares"]),
                        cost_basis=float(row["cost_basis"]),
                    )
                )
        portfolio = cls(holdings=holdings)
        return portfolio

    def fetch_prices(self) -> None:
        """Fetch current prices for all holdings."""
        tickers = [h.ticker for h in self.holdings]
        data = yf.download(tickers, period="1d", progress=False)
        close = data["Close"]
        if isinstance(close, pd.Series):
            close = close.to_frame(tickers[0])
        for holding in self.holdings:
            price = close[holding.ticker].dropna().iloc[-1]
            holding.current_price = float(price)
            holding.market_value = holding.current_price * holding.shares
            total_cost = holding.cost_basis * holding.shares
            holding.pnl = holding.market_value - total_cost
            holding.pnl_pct = (holding.pnl / total_cost) * 100 if total_cost else 0.0
        self._recalculate()

    def fetch_history(self, period: str = "1y") -> pd.DataFrame:
        """Fetch historical adjusted close prices for all holdings."""
        tickers = [h.ticker for h in self.holdings]
        data = yf.download(tickers, period=period, progress=False)
        close = data["Close"]
        if isinstance(close, pd.Series):
            close = close.to_frame(tickers[0])
        self.history = close.dropna()
        return self.history

    def portfolio_value_series(self) -> pd.Series:
        """Compute daily portfolio value from historical prices."""
        if self.history is None:
            raise ValueError("Call fetch_history() first")
        shares = {h.ticker: h.shares for h in self.holdings}
        value = pd.Series(0.0, index=self.history.index)
        for ticker, n in shares.items():
            if ticker in self.history.columns:
                value += self.history[ticker] * n
        return value

    def _recalculate(self) -> None:
        self.total_value = sum(h.market_value for h in self.holdings)
        self.total_cost = sum(h.cost_basis * h.shares for h in self.holdings)
        self.total_pnl = self.total_value - self.total_cost
        self.total_pnl_pct = (
            (self.total_pnl / self.total_cost) * 100 if self.total_cost else 0.0
        )
        for h in self.holdings:
            h.weight = (h.market_value / self.total_value) * 100 if self.total_value else 0.0

    def summary_df(self) -> pd.DataFrame:
        """Return a summary DataFrame of all holdings."""
        rows = []
        for h in self.holdings:
            rows.append(
                {
                    "Ticker": h.ticker,
                    "Shares": h.shares,
                    "Cost Basis": h.cost_basis,
                    "Price": h.current_price,
                    "Value": h.market_value,
                    "P&L": h.pnl,
                    "P&L %": h.pnl_pct,
                    "Weight %": h.weight,
                }
            )
        return pd.DataFrame(rows)
