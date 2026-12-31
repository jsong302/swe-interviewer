"""Builds order books from exchange messages and tells screens what has changed."""

from book import Book
from channel import Arrival, Channel
from level_update import Clear, LevelUpdate, Side
from screens import Screens


class PriceBoard:
    def __init__(self) -> None:
        self._channels: dict[str, Channel] = {}
        self._channel_of: dict[str, Channel] = {}  # by symbol
        self._books: dict[str, Book] = {}
        self._screens = Screens()

    def addSymbol(self, channel: str, symbol: str) -> None:
        self._channel_of[symbol] = self._channels.setdefault(channel, Channel())
        self._channel_of[symbol].symbols.append(symbol)
        self._books[symbol] = Book(symbol)

    # Messages from the exchange

    def update(self, channel: str, number: int, symbol: str, side: str, price: int, size: int) -> None:
        self._receive(self._channels[channel], LevelUpdate(number, Side(side), price, size), [symbol])

    def clear(self, channel: str, number: int) -> None:
        for symbol in self._channels[channel].symbols:
            self._books[symbol].on_message(Clear(number))
            self._show(symbol)

    def snapshot(self, symbol: str, number: int, bids: list[list[int]], asks: list[list[int]]) -> bool:
        if number < self._channel_of[symbol].last_missing:
            return False
        used = self._books[symbol].on_snapshot(number, bids, asks)
        self._show(symbol)
        return used

    # Requests from screens

    def watch(self, screen: str, symbol: str) -> bool:
        return self._screens.watch(screen, symbol, self._books[symbol].quote())

    def unwatch(self, screen: str, symbol: str) -> bool:
        return self._screens.unwatch(screen, symbol)

    def poll(self, screen: str, count: int) -> list[str]:
        return [str(quote) for quote in self._screens.take(screen, count)]

    def quote(self, symbol: str) -> str:
        return str(self._books[symbol].quote())

    def _receive(self, channel: Channel, message: LevelUpdate | Clear, symbols: list[str]) -> None:
        """Handles the next message of a channel. It is about these symbols."""
        arrival = channel.arrive(message.number)
        if arrival is Arrival.OLD:
            return
        changed = symbols
        if arrival is Arrival.AFTER_GAP:
            changed = channel.symbols  # the missing message can have been about any of them
            for symbol in changed:
                self._books[symbol].on_gap()
        for symbol in symbols:
            self._books[symbol].on_message(message)
        for symbol in changed:
            self._show(symbol)

    def _show(self, symbol: str) -> None:
        self._screens.show(symbol, self._books[symbol].quote())
