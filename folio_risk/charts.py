"""Plotly chart generation for portfolio reports."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from .analysis import MonteCarloResult, SectorAllocation
from .portfolio import Portfolio


COLORS = [
    "#636EFA", "#EF553B", "#00CC96", "#AB63FA", "#FFA15A",
    "#19D3F3", "#FF6692", "#B6E880", "#FF97FF", "#FECB52",
]


def allocation_pie(portfolio: Portfolio) -> str:
    """Pie chart of portfolio allocation by holding."""
    labels = [h.ticker for h in portfolio.holdings]
    values = [h.market_value for h in portfolio.holdings]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.4,
                marker=dict(colors=COLORS[: len(labels)]),
                textinfo="label+percent",
                hovertemplate="%{label}: $%{value:,.2f} (%{percent})<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title="Portfolio Allocation",
        height=450,
        margin=dict(t=60, b=20, l=20, r=20),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def correlation_heatmap(corr_matrix: pd.DataFrame) -> str:
    """Heatmap of correlation matrix between holdings."""
    fig = go.Figure(
        data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns.tolist(),
            y=corr_matrix.index.tolist(),
            colorscale="RdBu_r",
            zmin=-1,
            zmax=1,
            text=np.round(corr_matrix.values, 2),
            texttemplate="%{text}",
            hovertemplate="(%{x}, %{y}): %{z:.3f}<extra></extra>",
        )
    )
    fig.update_layout(
        title="Correlation Matrix (Daily Returns)",
        height=450,
        margin=dict(t=60, b=20, l=80, r=20),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def performance_chart(
    portfolio_values: pd.Series,
    benchmark_ticker: str = "SPY",
) -> str:
    """Historical performance of portfolio vs benchmark, normalized to 100."""
    import yfinance as yf

    bench = yf.download(benchmark_ticker, period="1y", progress=False)["Close"]
    if isinstance(bench, pd.DataFrame):
        bench = bench.iloc[:, 0]

    # Normalize both to 100 at start
    port_norm = (portfolio_values / portfolio_values.iloc[0]) * 100
    bench_norm = (bench / bench.iloc[0]) * 100

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=port_norm.index,
            y=port_norm.values,
            name="Portfolio",
            line=dict(color=COLORS[0], width=2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=bench_norm.index,
            y=bench_norm.values,
            name=benchmark_ticker,
            line=dict(color=COLORS[1], width=2, dash="dash"),
        )
    )
    fig.update_layout(
        title=f"Performance vs {benchmark_ticker} (Normalized to 100)",
        xaxis_title="Date",
        yaxis_title="Normalized Value",
        height=450,
        margin=dict(t=60, b=40, l=60, r=20),
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def monte_carlo_fan(mc_result: MonteCarloResult) -> str:
    """Fan chart showing Monte Carlo simulation confidence intervals."""
    days = np.arange(mc_result.paths.shape[1])

    fig = go.Figure()

    # 90% confidence band
    fig.add_trace(
        go.Scatter(
            x=np.concatenate([days, days[::-1]]),
            y=np.concatenate([mc_result.percentile_95, mc_result.percentile_5[::-1]]),
            fill="toself",
            fillcolor="rgba(99, 110, 250, 0.15)",
            line=dict(color="rgba(255,255,255,0)"),
            name="90% CI",
            hoverinfo="skip",
        )
    )

    # 50% confidence band
    fig.add_trace(
        go.Scatter(
            x=np.concatenate([days, days[::-1]]),
            y=np.concatenate([mc_result.percentile_75, mc_result.percentile_25[::-1]]),
            fill="toself",
            fillcolor="rgba(99, 110, 250, 0.3)",
            line=dict(color="rgba(255,255,255,0)"),
            name="50% CI",
            hoverinfo="skip",
        )
    )

    # Mean path
    fig.add_trace(
        go.Scatter(
            x=days,
            y=mc_result.mean_path,
            name="Mean",
            line=dict(color=COLORS[0], width=2),
        )
    )

    fig.update_layout(
        title="Monte Carlo Simulation (252 Trading Days)",
        xaxis_title="Trading Days",
        yaxis_title="Portfolio Value ($)",
        height=450,
        margin=dict(t=60, b=40, l=60, r=20),
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def sector_breakdown_bar(sector_alloc: SectorAllocation) -> str:
    """Bar chart of portfolio allocation by sector."""
    sectors = dict(sorted(sector_alloc.sectors.items(), key=lambda x: x[1], reverse=True))
    if sector_alloc.unknown_weight > 0:
        sectors["Unknown"] = sector_alloc.unknown_weight

    labels = list(sectors.keys())
    values = [v * 100 for v in sectors.values()]

    fig = go.Figure(
        data=[
            go.Bar(
                x=values,
                y=labels,
                orientation="h",
                marker=dict(color=COLORS[: len(labels)]),
                text=[f"{v:.1f}%" for v in values],
                textposition="auto",
                hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title="Sector Allocation",
        xaxis_title="Weight (%)",
        height=max(300, len(labels) * 40 + 100),
        margin=dict(t=60, b=40, l=120, r=20),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)
