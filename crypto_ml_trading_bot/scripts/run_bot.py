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
from bot.utils.simulation import run_paper_session


def main() -> None:
    parser = argparse.ArgumentParser(description="Run crypto ML bot in paper mode")
    parser.add_argument("--config", required=True, help="Path to YAML config")
    parser.add_argument("--data", required=True, help="Path to OHLCV CSV")
    args = parser.parse_args()

    config = load_config(args.config)
    df = load_ohlcv_csv(args.data)
    result = run_paper_session(df, config)

    print("=== MODEL TRAINING ===")
    print(f"Accuracy: {result.training_accuracy:.4f}")

    print("=== PAPER TRADING SESSION ===")
    for event in result.events:
        if event.action == "HALT":
            print(f"[{event.timestamp}] HALT: max daily loss breached. Equity={event.equity:.2f}")
            continue

        conf = f" conf={event.confidence:.3f}" if event.confidence is not None else ""
        if event.action == "BUY":
            print(
                f"[{event.timestamp}] BUY: units={event.units:.6f} "
                f"price={event.price:.2f}{conf}"
            )
        else:
            print(f"[{event.timestamp}] SELL: price={event.price:.2f}{conf} reason={event.reason}")

    print("=== SESSION SUMMARY ===")
    print(f"Final equity: {result.ending_equity:.2f}")
    print(f"PnL: {result.pnl_pct:.2f}%")
    print(f"Fees paid: {result.fees_paid:.2f}")


if __name__ == "__main__":
    main()
