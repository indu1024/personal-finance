from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class StrategyConfig:
    min_confidence_to_buy: float
    max_confidence_to_sell: float


@dataclass
class RiskConfig:
    max_position_fraction: float
    stop_loss_pct: float
    take_profit_pct: float
    max_daily_loss_pct: float


@dataclass
class MlConfig:
    test_size: float
    random_state: int


@dataclass
class ExecutionConfig:
    fee_pct: float


@dataclass
class AppConfig:
    trading_pair: str
    timeframe: str
    starting_cash: float
    strategy: StrategyConfig
    risk: RiskConfig
    ml: MlConfig
    execution: ExecutionConfig



def load_config(path: str | Path) -> AppConfig:
    with open(path, "r", encoding="utf-8") as f:
        raw: dict[str, Any] = yaml.safe_load(f)

    return AppConfig(
        trading_pair=raw["trading_pair"],
        timeframe=raw["timeframe"],
        starting_cash=float(raw["starting_cash"]),
        strategy=StrategyConfig(**raw["strategy"]),
        risk=RiskConfig(**raw["risk"]),
        ml=MlConfig(**raw["ml"]),
        execution=ExecutionConfig(**raw["execution"]),
    )
