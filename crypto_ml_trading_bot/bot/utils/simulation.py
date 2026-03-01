from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd

from bot.config.settings import AppConfig
from bot.execution.paper_broker import PaperBroker
from bot.features.indicators import build_features
from bot.ml.model import TrendModel
from bot.risk.manager import RiskManager, RiskState
from bot.strategy.engine import StrategyEngine


@dataclass
class TradeEvent:
    timestamp: str
    action: str
    price: float
    units: float
    confidence: float | None
    reason: str
    equity: float


@dataclass
class SimulationResult:
    training_accuracy: float
    starting_equity: float
    ending_equity: float
    pnl_pct: float
    fees_paid: float
    trades: int
    halted: bool
    equity_curve: list[dict[str, float | str]]
    events: list[TradeEvent]

    def to_dict(self) -> dict:
        return {
            "training_accuracy": self.training_accuracy,
            "starting_equity": self.starting_equity,
            "ending_equity": self.ending_equity,
            "pnl_pct": self.pnl_pct,
            "fees_paid": self.fees_paid,
            "trades": self.trades,
            "halted": self.halted,
            "equity_curve": self.equity_curve,
            "events": [asdict(event) for event in self.events],
        }


def run_paper_session(df: pd.DataFrame, config: AppConfig) -> SimulationResult:
    feat = build_features(df)
    model = TrendModel(random_state=config.ml.random_state)
    train_result = model.train(feat, test_size=config.ml.test_size, random_state=config.ml.random_state)

    strategy = StrategyEngine(
        min_confidence_to_buy=config.strategy.min_confidence_to_buy,
        max_confidence_to_sell=config.strategy.max_confidence_to_sell,
    )
    risk = RiskManager(
        max_position_fraction=config.risk.max_position_fraction,
        stop_loss_pct=config.risk.stop_loss_pct,
        take_profit_pct=config.risk.take_profit_pct,
        max_daily_loss_pct=config.risk.max_daily_loss_pct,
    )
    broker = PaperBroker(starting_cash=config.starting_cash, fee_pct=config.execution.fee_pct)
    risk_state = RiskState(daily_start_equity=config.starting_cash)

    events: list[TradeEvent] = []
    equity_curve: list[dict[str, float | str]] = []
    trades = 0

    for _, row in feat.iterrows():
        ts = row["timestamp"]
        price = float(row["close"])
        equity = broker.portfolio.equity(price)
        equity_curve.append({"timestamp": str(ts), "equity": equity, "price": price})

        if risk.should_halt(equity, risk_state):
            events.append(
                TradeEvent(
                    timestamp=str(ts),
                    action="HALT",
                    price=price,
                    units=broker.portfolio.position.units,
                    confidence=None,
                    reason="MAX_DAILY_LOSS",
                    equity=equity,
                )
            )
            break

        if broker.portfolio.position.units > 0:
            trigger = risk.stop_or_take_trigger(broker.portfolio.position.entry_price, price)
            if trigger is not None and broker.sell_all(price):
                trades += 1
                events.append(
                    TradeEvent(
                        timestamp=str(ts),
                        action="SELL",
                        price=price,
                        units=0.0,
                        confidence=None,
                        reason=trigger,
                        equity=broker.portfolio.equity(price),
                    )
                )
                continue

        up_prob = model.predict_up_probability(row)
        signal = strategy.decide(up_prob, broker.portfolio.position.units > 0)

        if signal.action == "BUY":
            units = risk.position_size_units(broker.portfolio.cash, price)
            if broker.buy(units, price):
                trades += 1
                events.append(
                    TradeEvent(
                        timestamp=str(ts),
                        action="BUY",
                        price=price,
                        units=units,
                        confidence=signal.confidence,
                        reason="MODEL_SIGNAL",
                        equity=broker.portfolio.equity(price),
                    )
                )
        elif signal.action == "SELL":
            if broker.sell_all(price):
                trades += 1
                events.append(
                    TradeEvent(
                        timestamp=str(ts),
                        action="SELL",
                        price=price,
                        units=0.0,
                        confidence=signal.confidence,
                        reason="MODEL_SIGNAL",
                        equity=broker.portfolio.equity(price),
                    )
                )

    final_price = float(feat.iloc[-1]["close"])
    final_equity = broker.portfolio.equity(final_price)
    pnl_pct = (final_equity - config.starting_cash) / config.starting_cash * 100

    return SimulationResult(
        training_accuracy=train_result.accuracy,
        starting_equity=config.starting_cash,
        ending_equity=final_equity,
        pnl_pct=pnl_pct,
        fees_paid=broker.portfolio.fees_paid,
        trades=trades,
        halted=risk_state.halted,
        equity_curve=equity_curve,
        events=events,
    )
