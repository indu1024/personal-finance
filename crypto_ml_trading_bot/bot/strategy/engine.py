from __future__ import annotations

from dataclasses import dataclass


@dataclass
class StrategySignal:
    action: str
    confidence: float


class StrategyEngine:
    def __init__(self, min_confidence_to_buy: float, max_confidence_to_sell: float) -> None:
        self.min_confidence_to_buy = min_confidence_to_buy
        self.max_confidence_to_sell = max_confidence_to_sell

    def decide(self, up_probability: float, has_position: bool) -> StrategySignal:
        if not has_position and up_probability >= self.min_confidence_to_buy:
            return StrategySignal(action="BUY", confidence=up_probability)
        if has_position and up_probability <= self.max_confidence_to_sell:
            return StrategySignal(action="SELL", confidence=up_probability)
        return StrategySignal(action="HOLD", confidence=up_probability)
