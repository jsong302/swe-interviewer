"""The order book of one symbol, and whether we can trust it."""

from level_update import LevelUpdate, Side
from levels import Levels
from quote import Quote


class Book:
    def __init__(self, symbol: str) -> None:
        self._symbol = symbol
        self._bids = Levels(max)
        self._asks = Levels(min)
        self._sure = True
        self._snapshot_number = 0
        self._kept: list[LevelUpdate] = []

    def on_update(self, update: LevelUpdate) -> None:
        if self._sure:
            self._apply(update)
        else:
            self._kept.append(update)

    def on_gap(self) -> None:
        self._sure = False

    def on_snapshot(self, number: int, bids: list[list[int]], asks: list[list[int]]) -> bool:
        if self._sure:
            return False
        self._bids.replace(bids)
        self._asks.replace(asks)
        self._snapshot_number = number
        self._sure = True
        for update in self._kept:
            self._apply(update)
        self._kept.clear()
        return True

    def quote(self) -> Quote:
        if not self._sure:
            return Quote(self._symbol, sure=False)
        return Quote(self._symbol, sure=True, bid=self._bids.best(), ask=self._asks.best())

    def _apply(self, update: LevelUpdate) -> None:
        if update.number <= self._snapshot_number:
            return  # the snapshot had it
        side = self._bids if update.side is Side.BID else self._asks
        side.set(update.price, update.size)
