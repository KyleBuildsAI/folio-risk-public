"""Advanced portfolio analysis: sector breakdown, correlations, Monte Carlo."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import yfinance as yf

from .portfolio import Portfolio


@dataclass
class SectorAllocation:
    """Sector allocation for the portfolio."""

    sectors: dict[str, float] = field(default_factory=dict)
    unknown_weight: float = 0.0


@dataclass
class MonteCarloResult:
    """Results of a Monte Carlo simulation."""

    paths: np.ndarray  # shape (n_simulations, n_days)
    mean_path: np.ndarray
    percentile_5: np.ndarray
    percentile_25: np.ndarray
    percentile_75: np.ndarray
    percentile_95: np.ndarray
    final_values: np.ndarray
    initial_value: float


def get_sector_allocation(portfolio: Portfolio) -> SectorAllocation:
    """Fetch sector information for each holding and compute weighted allocation."""
    sectors: dict[str, float] = {}
    unknown_weight = 0.0

    for holding in portfolio.holdings:
        try:
            info = yf.Ticker(holding.ticker).info
            sector = info.get("sector", "Unknown")
        except Exception:
            sector = "Unknown"

        weight = holding.weight / 100.0
        if sector == "Unknown":
            unknown_weight += weight
        else:
            sectors[sector] = sectors.get(sector, 0.0) + weight

    return SectorAllocation(sectors=sectors, unknown_weight=unknown_weight)


def correlation_matrix(history: pd.DataFrame) -> pd.DataFrame:
    """Compute the correlation matrix of daily returns between holdings."""
    returns = history.pct_change().dropna()
    return returns.corr()


def monte_carlo_simulation(
    portfolio: Portfolio,
    n_simulations: int = 1000,
    n_days: int = 252,
) -> MonteCarloResult:
    """Run Monte Carlo simulation on portfolio future value.

    Uses geometric Brownian motion based on historical return distribution.
    """
    if portfolio.history is None:
        raise ValueError("Portfolio history must be fetched before simulation")

    value_series = portfolio.portfolio_value_series()
    returns = value_series.pct_change().dropna()

    mu = returns.mean()
    sigma = returns.std()
    initial_value = value_series.iloc[-1]

    # Generate random paths
    rng = np.random.default_rng(seed=42)
    random_returns = rng.normal(mu, sigma, size=(n_simulations, n_days))

    # Cumulative product to build price paths
    paths = np.zeros((n_simulations, n_days + 1))
    paths[:, 0] = initial_value
    for t in range(1, n_days + 1):
        paths[:, t] = paths[:, t - 1] * (1 + random_returns[:, t - 1])

    mean_path = np.mean(paths, axis=0)
    p5 = np.percentile(paths, 5, axis=0)
    p25 = np.percentile(paths, 25, axis=0)
    p75 = np.percentile(paths, 75, axis=0)
    p95 = np.percentile(paths, 95, axis=0)
    final_values = paths[:, -1]

    return MonteCarloResult(
        paths=paths,
        mean_path=mean_path,
        percentile_5=p5,
        percentile_25=p25,
        percentile_75=p75,
        percentile_95=p95,
        final_values=final_values,
        initial_value=float(initial_value),
    )
