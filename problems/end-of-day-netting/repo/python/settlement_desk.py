"""Nets the trades of each day and tells the members what they get and what they owe."""

from day_ledger import DayLedger
from early_changes import Change, EarlyChanges
from statement import statement_lines
from trade import Trade
from trade_store import TradeStore


class SettlementDesk:
    def __init__(self) -> None:
        self._trades = TradeStore()
        self._early = EarlyChanges()
        self._days = [DayLedger()]  # the last one is open

    # Messages from the exchange

    def trade(self, id: str, buyer: str, seller: str, symbol: str, qty: int, price: int) -> bool:
        if self._trades.find(id):
            return False
        trade = Trade(id, buyer, seller, symbol, qty, price)
        change = self._early.take(id)
        if change and change.cancel:
            return False
        if change:
            trade = trade.amended(change.version, change.qty, change.price)
        self._trades.put(trade)
        self._open_day.book(trade)
        return True

    def amend(self, id: str, version: int, qty: int, price: int) -> bool:
        trade = self._trades.find(id)
        if trade is None:
            self._early.keep(id, Change(version, qty=qty, price=price))
            return False
        if version <= trade.version:
            return False
        amended = trade.amended(version, qty, price)
        self._trades.put(amended)
        self._open_day.book(trade.opposite())
        self._open_day.book(amended)
        return True

    def cancel(self, id: str, version: int) -> bool:
        trade = self._trades.find(id)
        if trade is None:
            self._early.keep(id, Change(version, cancel=True))
            return False
        self._trades.remove(id)
        self._open_day.book(trade.opposite())
        return True

    # The end of the day

    def closeDay(self) -> int:
        self._days.append(DayLedger())
        return len(self._days) - 1

    # Questions

    def shares(self, member: str, symbol: str) -> int:
        return self._open_day.shares(member, symbol)

    def cash(self, member: str) -> int:
        return self._open_day.cash(member)

    def mostOwing(self, count: int) -> list[str]:
        return self._open_day.most_owing(count)

    def statement(self, day: int, member: str) -> list[str]:
        return statement_lines(self._days[day - 1], member)

    @property
    def _open_day(self) -> DayLedger:
        return self._days[-1]
