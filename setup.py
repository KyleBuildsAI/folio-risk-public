"""Setup script for folio-risk."""

from setuptools import setup, find_packages
from pathlib import Path

readme = Path(__file__).parent / "README.md"
long_description = readme.read_text() if readme.exists() else ""

setup(
    name="folio-risk",
    version="0.1.0",
    description="Analyze stock portfolio risk with Sharpe ratio, VaR, correlation matrices, and Monte Carlo simulations",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="OpenClaw",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "yfinance>=0.2.31",
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "plotly>=5.18.0",
        "jinja2>=3.1.2",
        "typer[all]>=0.9.0",
        "pyyaml>=6.0.1",
    ],
    entry_points={
        "console_scripts": [
            "folio-risk=folio_risk.cli:app",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Financial and Insurance Industry",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Office/Business :: Financial :: Investment",
    ],
    include_package_data=True,
    package_data={"": ["templates/*.html"]},
)
