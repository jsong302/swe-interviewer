from __future__ import annotations

from collections import defaultdict

from account import Account
from bar import Bar
from book import Book
from exchange import Exchange
from fees import Fees
from history import History
from order import Order
from side import Side


class Simulator:
    """Trades on past prices, one bar at a time, and keeps the accounts."""

    def __init__(self, cash: int, delay: int, share: int, rate: int, minimum: int) -> None:
        self._delay = delay
        self._exchange = Exchange(share)
        self._fees = Fees(rate, minimum)
        self._account = Account(cash)
        self._history = History(cash)
        self._orders: list[Order] = []
        self._books: dict[str, Book] = defaultdict(Book)

    def place(self, symbol: str, side: str, quantity: int, limit: int, now: int) -> int:
        number = len(self._orders) + 1
        order = Order(number, Side(side), quantity, limit or None, now + self._delay)
        self._orders.append(order)
        self._books[symbol].add(order)
        return number

    def cancel(self, order: int, now: int) -> bool:
        found = self._find(order)
        if found is None or found.left == 0 or found.cancelled is not None:
            return False
        found.cancelled = now + self._delay
        return True

    def bar(self, symbol: str, start: int, end: int, first: int, high: int, low: int, last: int, volume: int) -> list[str]:
        trades = self._exchange.match(self._books[symbol], Bar(start, end, first, high, low, last, volume))
        for trade in trades:
            fee = self._fees.charge(trade.order, trade.quantity)
            self._account.trade(symbol, trade.order.side, trade.quantity, trade.price, fee)
        self._account.mark(symbol, last)
        self._history.add(self._account.cash + self._account.value)
        return [str(trade) for trade in trades]

    def split(self, symbol: str, ratio: int) -> None:
        self._books[symbol].split(ratio)
        self._account.split(symbol, ratio)

    def order(self, order: int) -> list[int]:
        found = self._find(order)
        return [0, 0] if found is None else [found.traded, found.fee]

    def position(self, symbol: str) -> int:
        return self._account.shares(symbol)

    def result(self) -> list[int]:
        account = self._account
        return [account.cash, account.value, account.costs, self._history.deepest_fall()]

    def _find(self, number: int) -> Order | None:
        return self._orders[number - 1] if 1 <= number <= len(self._orders) else None
