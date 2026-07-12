# Alpaca Multi-Asset Momentum Trading System

Complete end-to-end course project using **Alpaca paper trading only**.

## Features

- Five-stock universe: AAPL, MSFT, NVDA, AMZN, GOOG
- Historical Alpaca OHLCV pipeline plus offline demo data
- SMA20/SMA50 momentum strategy with RSI14 filter
- Position sizing, 50% exposure cap, 3% stop-loss, 6% take-profit, 2% daily-loss guard
- Mock execution and Alpaca paper order routing
- Backtest mode and paper mode
- Streamlit dashboard with start/stop controls
- Positions, P&L, signals, orders, logs, equity curve, drawdown, trade count, hit rate
- Tests, configuration, secure `.env`, and documentation

## Architecture

```text
Alpaca / Demo Data
       ↓
Data Pipeline
       ↓
SMA + RSI Signal Generator
       ↓
Risk Manager
       ↓
Mock Broker / Alpaca Paper Broker
       ↓
Positions, P&L, Logs
       ↓
Streamlit UI
```

## Setup

```bash
conda create -n alpaca_system python=3.11 -y
conda activate alpaca_system
pip install -r requirements.txt
cp .env.example .env
```

API keys can stay blank for demo and backtest. Later, paste **paper account** keys into `.env`.

## Run

```bash
streamlit run ui/app.py
python main.py --mode backtest
python main.py --mode mock
python main.py --mode paper
pytest -q
```

## Strategy

BUY when SMA20 crosses above SMA50 and RSI14 is below 70. SELL when SMA20 crosses below SMA50 or RSI falls below 30. Long-only.

The intuition is to capture medium-term momentum while avoiding entry after an extremely overbought move.

## Safety and credentials

- `paper_trading_only: true` must remain enabled.
- Alpaca is initialized with `TradingClient(..., paper=True)`.
- `.env` is excluded by `.gitignore`.
- Never commit real keys.
- Never add credit-card information or use a live-money account.

## Folder structure

```text
config/      settings and YAML configuration
data/        Alpaca/demo data pipeline
strategy/    indicators and signals
risk/        limits and sizing
execution/   mock and Alpaca paper orders
engine/      end-to-end trading cycle
backtest/    simulation and metrics
ui/          Streamlit dashboard
tests/       automated tests
logs/        runtime CSV and system logs
output/      backtest outputs
```

## Limitations

Paper fills differ from real fills. SMA signals lag. CSV storage is not a production database. The backtest does not model taxes and uses only a simple slippage assumption. Demo data is for software demonstration, not evidence of profitability.

## Improvements

WebSocket streaming, order reconciliation, limit orders, transaction-cost calibration, volatility targeting, walk-forward validation, database persistence, Docker, CI/CD, cloud deployment, and alerts.

## Group contributions

- **Yuxin Ge:** architecture, coding, strategy, risk controls, UI, testing, documentation.

## Video Walkthrough

The full 10–15 minute project walkthrough is available with a google drive link.

## Example Results

Using approximately five years of Alpaca historical data across AAPL, MSFT, NVDA, AMZN, and GOOG:

- Initial capital: $100,000
- Final equity: $93,670.92
- Cumulative return: -6.33%
- Sharpe ratio: -0.27
- Maximum drawdown: -12.02%
- Closed trades: 63
- Hit rate: 34.92%

The system also successfully generated an AAPL BUY signal and submitted a 31-share market order to Alpaca's paper trading environment. The order was accepted while the market was closed.
