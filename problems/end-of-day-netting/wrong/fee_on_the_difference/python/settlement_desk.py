"""Nets the trades of each day and tells the members what they get and what they owe."""

from day_ledger import DayLedger
from early_changes import Change, EarlyChanges
from statement import statement_lines
from trade import Status, Trade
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
            trade = trade.now(Status.CANCELLED)  # remembered, because the trade may be sent again
        elif change:
            trade = trade.amended(change.version, change.qty, change.price)
        self._replace(None, trade)
        return trade.status is Status.COUNTS

    def amend(self, id: str, version: int, qty: int, price: int) -> bool:
        trade = self._trades.find(id)
        if trade is None:
            self._early.keep(id, Change(version, qty=qty, price=price))
            return False
        if trade.status is Status.CANCELLED or version <= trade.version:
            return False
        self._replace(trade, trade.amended(version, qty, price))
        return True

    def cancel(self, id: str, version: int) -> bool:
        trade = self._trades.find(id)
        if trade is None:
            self._early.keep(id, Change(version, cancel=True))
            return False
        if trade.status is Status.CANCELLED:
            return False
        self._replace(trade, trade.now(Status.CANCELLED))
        return True

    # Requests from our own staff

    def hold(self, id: str) -> bool:
        return self._switch(id, Status.COUNTS, Status.ON_HOLD)

    def release(self, id: str) -> bool:
        return self._switch(id, Status.ON_HOLD, Status.COUNTS)

    def _switch(self, id: str, before: Status, after: Status) -> bool:
        trade = self._trades.find(id)
        if trade is None or trade.status is not before:
            return False
        self._replace(trade, trade.now(after))
        return True

    def _replace(self, old: Trade | None, new: Trade) -> None:
        """The only place where trades are booked: the open day gets the difference between the two."""
        self._trades.put(new)
        if old and old.status is new.status is Status.COUNTS:
            self._open_day.change(old, new)
            return
        if old and old.status is Status.COUNTS:
            self._open_day.take_back(old)
        if new.status is Status.COUNTS:
            self._open_day.book(new)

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
