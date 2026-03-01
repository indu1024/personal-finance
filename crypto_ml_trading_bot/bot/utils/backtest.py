from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from bot.config.settings import AppConfig
from bot.utils.simulation import run_paper_session


@dataclass
class BacktestResult:
    starting_equity: float
    ending_equity: float
    total_return_pct: float
    trades: int
    halted: bool



def run_backtest(df: pd.DataFrame, config: AppConfig) -> BacktestResult:
    simulation = run_paper_session(df, config)

    return BacktestResult(
        starting_equity=config.starting_cash,
        ending_equity=simulation.ending_equity,
        total_return_pct=simulation.pnl_pct,
        trades=simulation.trades,
        halted=simulation.halted,
    )
