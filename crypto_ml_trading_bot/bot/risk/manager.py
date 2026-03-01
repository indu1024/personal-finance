from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RiskState:
    daily_start_equity: float
    halted: bool = False


class RiskManager:
    def __init__(
        self,
        max_position_fraction: float,
        stop_loss_pct: float,
        take_profit_pct: float,
        max_daily_loss_pct: float,
    ) -> None:
        self.max_position_fraction = max_position_fraction
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
        self.max_daily_loss_pct = max_daily_loss_pct

    def position_size_units(self, cash: float, price: float) -> float:
        allocation = cash * self.max_position_fraction
        if price <= 0:
            return 0.0
        return allocation / price

    def should_halt(self, equity: float, state: RiskState) -> bool:
        drawdown = (state.daily_start_equity - equity) / max(state.daily_start_equity, 1e-9)
        if drawdown >= self.max_daily_loss_pct:
            state.halted = True
        return state.halted

    def stop_or_take_trigger(self, entry_price: float, current_price: float) -> str | None:
        if entry_price <= 0:
            return None
        pnl_pct = (current_price - entry_price) / entry_price
        if pnl_pct <= -self.stop_loss_pct:
            return "STOP_LOSS"
        if pnl_pct >= self.take_profit_pct:
            return "TAKE_PROFIT"
        return None
