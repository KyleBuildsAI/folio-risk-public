"""Command-line interface for folio-risk."""

from __future__ import annotations

from pathlib import Path

import typer

from . import __version__

app = typer.Typer(
    name="folio-risk",
    help="Analyze stock portfolio risk with Sharpe ratio, VaR, correlation matrices, and Monte Carlo simulations.",
    add_completion=False,
)


def version_callback(value: bool) -> None:
    if value:
        typer.echo(f"folio-risk {__version__}")
        raise typer.Exit()


@app.command()
def analyze(
    portfolio_file: Path = typer.Argument(
        ...,
        help="Path to portfolio YAML or CSV file.",
        exists=True,
        readable=True,
    ),
    output: Path = typer.Option(
        "report.html",
        "-o",
        "--output",
        help="Output path for the HTML report.",
    ),
    benchmark: str = typer.Option(
        "SPY",
        "--benchmark",
        "-b",
        help="Benchmark ticker symbol.",
    ),
    period: str = typer.Option(
        "1y",
        "--period",
        "-p",
        help="Historical data period (e.g., 6mo, 1y, 2y, 5y).",
    ),
    simulations: int = typer.Option(
        1000,
        "--simulations",
        "-s",
        help="Number of Monte Carlo simulation paths.",
    ),
    version: bool = typer.Option(
        False,
        "--version",
        "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
) -> None:
    """Analyze a stock portfolio and generate a risk report."""
    from .analysis import correlation_matrix, get_sector_allocation, monte_carlo_simulation
    from .metrics import compute_risk_metrics
    from .portfolio import Portfolio
    from .report import generate_report

    typer.echo(f"Loading portfolio from {portfolio_file}...")
    portfolio = Portfolio.from_file(portfolio_file)

    typer.echo("Fetching current prices...")
    portfolio.fetch_prices()

    typer.echo(f"Fetching {period} historical data...")
    portfolio.fetch_history(period=period)

    typer.echo("Computing risk metrics...")
    value_series = portfolio.portfolio_value_series()
    risk_metrics = compute_risk_metrics(value_series, benchmark_ticker=benchmark)

    typer.echo("Analyzing sector allocation...")
    sector_alloc = get_sector_allocation(portfolio)

    typer.echo("Computing correlations...")
    corr = correlation_matrix(portfolio.history)

    typer.echo(f"Running Monte Carlo simulation ({simulations} paths)...")
    mc_result = monte_carlo_simulation(portfolio, n_simulations=simulations)

    typer.echo("Generating report...")
    report_path = generate_report(
        portfolio=portfolio,
        risk_metrics=risk_metrics,
        corr_matrix=corr,
        sector_alloc=sector_alloc,
        mc_result=mc_result,
        benchmark=benchmark,
        output_path=str(output),
    )

    # Print summary to console
    typer.echo("\n--- Portfolio Summary ---")
    typer.echo(f"Total Value:   ${portfolio.total_value:,.2f}")
    typer.echo(f"Total P&L:     ${portfolio.total_pnl:,.2f} ({portfolio.total_pnl_pct:+.2f}%)")
    typer.echo(f"Sharpe Ratio:  {risk_metrics.sharpe_ratio:.3f}")
    typer.echo(f"Sortino Ratio: {risk_metrics.sortino_ratio:.3f}")
    typer.echo(f"Beta:          {risk_metrics.beta:.3f}")
    typer.echo(f"Max Drawdown:  {risk_metrics.max_drawdown_pct:.2f}%")
    typer.echo(f"VaR (95%):     {risk_metrics.var_95 * 100:.2f}%")
    typer.echo(f"\nReport saved to: {report_path}")
