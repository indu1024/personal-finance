from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Position:
    units: float = 0.0
    entry_price: float = 0.0


@dataclass
class Portfolio:
    cash: float
    position: Position
    fees_paid: float = 0.0

    def equity(self, mark_price: float) -> float:
        return self.cash + self.position.units * mark_price


class PaperBroker:
    def __init__(self, starting_cash: float, fee_pct: float) -> None:
        self.portfolio = Portfolio(cash=starting_cash, position=Position())
        self.fee_pct = fee_pct

    def buy(self, units: float, price: float) -> bool:
        if units <= 0:
            return False
        cost = units * price
        fee = cost * self.fee_pct
        total = cost + fee
        if total > self.portfolio.cash:
            return False

        existing = self.portfolio.position
        new_units = existing.units + units
        if new_units <= 0:
            return False
        avg_entry = ((existing.units * existing.entry_price) + (units * price)) / new_units

        self.portfolio.cash -= total
        self.portfolio.position.units = new_units
        self.portfolio.position.entry_price = avg_entry
        self.portfolio.fees_paid += fee
        return True

    def sell_all(self, price: float) -> bool:
        units = self.portfolio.position.units
        if units <= 0:
            return False
        gross = units * price
        fee = gross * self.fee_pct
        self.portfolio.cash += gross - fee
        self.portfolio.position = Position()
        self.portfolio.fees_paid += fee
        return True
