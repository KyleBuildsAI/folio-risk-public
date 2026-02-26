"""Risk metrics calculations."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import yfinance as yf


TRADING_DAYS = 252
RISK_FREE_RATE = 0.05


@dataclass
class RiskMetrics:
    """Computed risk metrics for a portfolio."""

    daily_returns_mean: float
    daily_returns_std: float
    annualized_return: float
    annualized_std: float
    sharpe_ratio: float
    sortino_ratio: float
    beta: float
    alpha: float
    max_drawdown: float
    max_drawdown_pct: float
    var_95: float
    var_99: float
    cvar_95: float


def daily_returns(prices: pd.Series) -> pd.Series:
    """Compute daily percentage returns from a price series."""
    return prices.pct_change().dropna()


def compute_risk_metrics(
    portfolio_values: pd.Series,
    benchmark_ticker: str = "SPY",
    risk_free_rate: float = RISK_FREE_RATE,
) -> RiskMetrics:
    """Calculate comprehensive risk metrics for a portfolio value series."""
    port_returns = daily_returns(portfolio_values)
    daily_rf = risk_free_rate / TRADING_DAYS

    # Annualized return and standard deviation
    mean_daily = port_returns.mean()
    std_daily = port_returns.std()
    ann_return = mean_daily * TRADING_DAYS
    ann_std = std_daily * np.sqrt(TRADING_DAYS)

    # Sharpe ratio
    sharpe = (ann_return - risk_free_rate) / ann_std if ann_std != 0 else 0.0

    # Sortino ratio (downside deviation)
    downside = port_returns[port_returns < daily_rf]
    downside_std = downside.std() * np.sqrt(TRADING_DAYS) if len(downside) > 0 else 0.0
    sortino = (ann_return - risk_free_rate) / downside_std if downside_std != 0 else 0.0

    # Beta and alpha vs benchmark
    bench_data = yf.download(benchmark_ticker, period="1y", progress=False)["Close"]
    if isinstance(bench_data, pd.DataFrame):
        bench_data = bench_data.iloc[:, 0]
    bench_returns = daily_returns(bench_data)

    # Align dates
    aligned = pd.DataFrame(
        {"port": port_returns, "bench": bench_returns}
    ).dropna()

    if len(aligned) > 1:
        cov_matrix = np.cov(aligned["port"], aligned["bench"])
        bench_var = cov_matrix[1, 1]
        beta = cov_matrix[0, 1] / bench_var if bench_var != 0 else 0.0
        bench_ann = aligned["bench"].mean() * TRADING_DAYS
        alpha = ann_return - (risk_free_rate + beta * (bench_ann - risk_free_rate))
    else:
        beta = 0.0
        alpha = 0.0

    # Max drawdown
    cumulative = (1 + port_returns).cumprod()
    running_max = cumulative.cummax()
    drawdown = cumulative - running_max
    max_dd = drawdown.min()
    max_dd_pct = (drawdown / running_max).min() * 100

    # Value at Risk (historical)
    var_95 = np.percentile(port_returns, 5)
    var_99 = np.percentile(port_returns, 1)

    # Conditional VaR (Expected Shortfall)
    cvar_95 = port_returns[port_returns <= var_95].mean()

    return RiskMetrics(
        daily_returns_mean=float(mean_daily),
        daily_returns_std=float(std_daily),
        annualized_return=float(ann_return),
        annualized_std=float(ann_std),
        sharpe_ratio=float(sharpe),
        sortino_ratio=float(sortino),
        beta=float(beta),
        alpha=float(alpha),
        max_drawdown=float(max_dd),
        max_drawdown_pct=float(max_dd_pct),
        var_95=float(var_95),
        var_99=float(var_99),
        cvar_95=float(cvar_95) if not np.isnan(cvar_95) else float(var_95),
    )
