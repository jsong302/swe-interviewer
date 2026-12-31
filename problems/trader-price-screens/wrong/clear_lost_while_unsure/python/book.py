"""The order book of one symbol, and whether we can trust it."""

from level_update import Clear, LevelUpdate, Side
from levels import Levels
from quote import Quote


class Book:
    def __init__(self, symbol: str) -> None:
        self._symbol = symbol
        self._bids = Levels(sign=-1)
        self._asks = Levels(sign=1)
        self._sure = True
        self._snapshot_number = 0
        self._kept: list[LevelUpdate | Clear] = []

    def on_message(self, message: LevelUpdate | Clear) -> None:
        if self._sure:
            self._apply(message)
        elif isinstance(message, LevelUpdate):
            self._kept.append(message)

    def on_gap(self) -> None:
        self._sure = False

    def on_snapshot(self, number: int, bids: list[list[int]], asks: list[list[int]]) -> bool:
        if self._sure:
            return False
        self._bids.replace(bids)
        self._asks.replace(asks)
        self._snapshot_number = number
        self._sure = True
        for message in self._kept:
            self._apply(message)
        self._kept.clear()
        return True

    def quote(self) -> Quote:
        if not self._sure:
            return Quote(self._symbol, sure=False)
        return Quote(self._symbol, sure=True, bid=self._bids.best(), ask=self._asks.best())

    def _apply(self, message: LevelUpdate | Clear) -> None:
        if message.number <= self._snapshot_number:
            return  # the snapshot had it
        match message:
            case Clear():
                self._bids.replace([])
                self._asks.replace([])
            case LevelUpdate(side=Side.BID):
                self._bids.set(message.price, message.size)
            case LevelUpdate(side=Side.ASK):
                self._asks.set(message.price, message.size)
