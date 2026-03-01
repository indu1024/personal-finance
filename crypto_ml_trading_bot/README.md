# Crypto ML Trading Bot (Paper Trading First)

An ML-driven cryptocurrency trading bot that analyzes trend signals and executes trades based on user-defined strategies.

## What it includes
- OHLCV CSV data ingestion
- Feature engineering (returns, moving averages, RSI-like momentum)
- ML classifier for next-candle direction
- Strategy layer with confidence thresholds
- Risk controls:
  - max position fraction
  - per-trade stop loss / take profit
  - max daily loss cutoff
- Automated paper trading loop
- Backtest simulator

## Safety
- Default mode is **paper trading**.
- This project is educational and not financial advice.

## Quick Start
```bash
cd /Users/indumathi/Documents/Playground/crypto_ml_trading_bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create config and sample data:
```bash
cp config.example.yaml config.yaml
```

Backtest:
```bash
python scripts/run_backtest.py --config config.yaml --data data/sample_btcusdt_1h.csv
```

Paper bot loop:
```bash
python scripts/run_bot.py --config config.yaml --data data/sample_btcusdt_1h.csv
```

Web dashboard:
```bash
python scripts/run_dashboard.py --config config.yaml --data data/sample_btcusdt_1h.csv --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000` for metrics, equity curve, and trade log.

## Project Layout
- `bot/` core trading modules
- `scripts/` run entrypoints
- `tests/` unit tests
