"""HTML report generation using Jinja2."""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .analysis import MonteCarloResult, SectorAllocation
from .charts import (
    allocation_pie,
    correlation_heatmap,
    monte_carlo_fan,
    performance_chart,
    sector_breakdown_bar,
)
from .metrics import RiskMetrics
from .portfolio import Portfolio

import pandas as pd


TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def generate_report(
    portfolio: Portfolio,
    risk_metrics: RiskMetrics,
    corr_matrix: pd.DataFrame,
    sector_alloc: SectorAllocation,
    mc_result: MonteCarloResult,
    benchmark: str = "SPY",
    output_path: str = "report.html",
) -> Path:
    """Generate a full HTML report and write it to disk."""
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
    template = env.get_template("report.html")

    # Build chart HTML fragments
    chart_allocation = allocation_pie(portfolio)
    chart_correlation = correlation_heatmap(corr_matrix)
    chart_performance = performance_chart(portfolio.portfolio_value_series(), benchmark)
    chart_monte_carlo = monte_carlo_fan(mc_result)
    chart_sectors = sector_breakdown_bar(sector_alloc)

    # Format metrics for display
    metrics = asdict(risk_metrics)
    formatted_metrics = {
        "Annualized Return": f"{metrics['annualized_return'] * 100:.2f}%",
        "Annualized Volatility": f"{metrics['annualized_std'] * 100:.2f}%",
        "Sharpe Ratio": f"{metrics['sharpe_ratio']:.3f}",
        "Sortino Ratio": f"{metrics['sortino_ratio']:.3f}",
        "Beta": f"{metrics['beta']:.3f}",
        "Alpha": f"{metrics['alpha'] * 100:.2f}%",
        "Max Drawdown": f"{metrics['max_drawdown_pct']:.2f}%",
        "VaR (95%)": f"{metrics['var_95'] * 100:.2f}%",
        "VaR (99%)": f"{metrics['var_99'] * 100:.2f}%",
        "CVaR (95%)": f"{metrics['cvar_95'] * 100:.2f}%",
    }

    # Monte Carlo summary
    mc_summary = {
        "Initial Value": f"${mc_result.initial_value:,.2f}",
        "Mean Final Value": f"${mc_result.final_values.mean():,.2f}",
        "Median Final Value": f"${float(__import__('numpy').median(mc_result.final_values)):,.2f}",
        "5th Percentile": f"${float(__import__('numpy').percentile(mc_result.final_values, 5)):,.2f}",
        "95th Percentile": f"${float(__import__('numpy').percentile(mc_result.final_values, 95)):,.2f}",
    }

    # Holdings table
    holdings_html = portfolio.summary_df().to_html(
        index=False,
        float_format=lambda x: f"{x:,.2f}",
        classes="data-table",
    )

    html = template.render(
        title="Portfolio Risk Report",
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_value=f"${portfolio.total_value:,.2f}",
        total_pnl=f"${portfolio.total_pnl:,.2f}",
        total_pnl_pct=f"{portfolio.total_pnl_pct:.2f}%",
        benchmark=benchmark,
        holdings_table=holdings_html,
        formatted_metrics=formatted_metrics,
        mc_summary=mc_summary,
        chart_allocation=chart_allocation,
        chart_correlation=chart_correlation,
        chart_performance=chart_performance,
        chart_monte_carlo=chart_monte_carlo,
        chart_sectors=chart_sectors,
    )

    out = Path(output_path)
    out.write_text(html)
    return out.resolve()
