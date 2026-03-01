#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bot.config.settings import load_config
from bot.data.loader import load_ohlcv_csv
from bot.utils.backtest import run_backtest


def main() -> None:
    parser = argparse.ArgumentParser(description="Run crypto ML trading bot backtest")
    parser.add_argument("--config", required=True, help="Path to YAML config")
    parser.add_argument("--data", required=True, help="Path to OHLCV CSV")
    args = parser.parse_args()

    config = load_config(args.config)
    df = load_ohlcv_csv(args.data)
    result = run_backtest(df, config)

    print("=== BACKTEST RESULT ===")
    print(f"Starting equity: {result.starting_equity:.2f}")
    print(f"Ending equity:   {result.ending_equity:.2f}")
    print(f"Total return:    {result.total_return_pct:.2f}%")
    print(f"Trades:          {result.trades}")
    print(f"Risk halted:     {result.halted}")


if __name__ == "__main__":
    main()
