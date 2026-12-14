# folio-risk

AI-assisted prototype &middot; [Download source](https://github.com/KyleBuildsAI/folio-risk-public/archive/refs/heads/main.zip)

Run the setup commands from the extracted project folder in a Python virtual environment.

Stock portfolio risk analysis tool. Generates comprehensive HTML reports with interactive Plotly charts covering allocation, risk metrics, correlations, and Monte Carlo simulations.

## Features

- **Portfolio Loading** - Import holdings from YAML or CSV files (ticker, shares, cost basis)
- **Live Pricing** - Fetch current and historical prices via Yahoo Finance
- **Risk Metrics** - Sharpe ratio, Sortino ratio, beta, alpha, max drawdown, VaR, CVaR
- **Sector Analysis** - Automatic sector classification and weighted allocation breakdown
- **Correlation Matrix** - Pairwise correlation of daily returns across holdings
- **Monte Carlo Simulation** - 1,000-path forward projection with confidence intervals
- **HTML Reports** - Dark-themed interactive reports with embedded Plotly charts

## Installation

```bash
pip install -r requirements.txt
pip install -e .
```

## Usage

### 1. Create a portfolio file

**YAML format** (`portfolio.yaml`):

```yaml
holdings:
  - ticker: AAPL
    shares: 50
    cost_basis: 150.00
  - ticker: MSFT
    shares: 30
    cost_basis: 280.00
  - ticker: GOOGL
    shares: 20
    cost_basis: 120.00
  - ticker: AMZN
    shares: 25
    cost_basis: 130.00
  - ticker: NVDA
    shares: 40
    cost_basis: 450.00
```

**CSV format** (`portfolio.csv`):

```csv
ticker,shares,cost_basis
AAPL,50,150.00
MSFT,30,280.00
GOOGL,20,120.00
```

### 2. Generate a report

```bash
# Basic usage
folio-risk analyze portfolio.yaml

# Custom output and benchmark
folio-risk analyze portfolio.yaml -o my_report.html --benchmark QQQ

# Two-year lookback with more simulations
folio-risk analyze portfolio.yaml --period 2y --simulations 5000
```

### 3. Run as module

```bash
python -m folio_risk analyze portfolio.yaml
```

## CLI Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--output` | `-o` | `report.html` | Output path for HTML report |
| `--benchmark` | `-b` | `SPY` | Benchmark ticker for comparison |
| `--period` | `-p` | `1y` | Historical data period |
| `--simulations` | `-s` | `1000` | Number of Monte Carlo paths |
| `--version` | `-v` | | Show version and exit |

## Report Contents

The generated HTML report includes:

1. **Summary Cards** - Total value, P&L, Sharpe ratio, max drawdown
2. **Holdings Table** - Per-position breakdown with weight, P&L, and current price
3. **Risk Metrics Panel** - All computed risk metrics in a grid layout
4. **Performance Chart** - Normalized portfolio vs benchmark performance
5. **Allocation Pie** - Portfolio weight by holding
6. **Sector Breakdown** - Horizontal bar chart of sector exposure
7. **Correlation Heatmap** - Annotated heatmap of return correlations
8. **Monte Carlo Fan Chart** - Projected value with 50% and 90% confidence bands
9. **Monte Carlo Summary** - Mean, median, and percentile final values

## Risk Metrics Explained

| Metric | Description |
|--------|-------------|
| **Annualized Return** | Mean daily return scaled to 252 trading days |
| **Annualized Volatility** | Standard deviation of daily returns, annualized |
| **Sharpe Ratio** | Risk-adjusted return relative to risk-free rate (5%) |
| **Sortino Ratio** | Like Sharpe but only penalizes downside volatility |
| **Beta** | Sensitivity to benchmark movements |
| **Alpha** | Excess return beyond what beta explains |
| **Max Drawdown** | Largest peak-to-trough decline |
| **VaR (95%)** | Maximum expected daily loss at 95% confidence |
| **VaR (99%)** | Maximum expected daily loss at 99% confidence |
| **CVaR (95%)** | Average loss in the worst 5% of days |

## License

MIT
