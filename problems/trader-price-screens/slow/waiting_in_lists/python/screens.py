"""Knows what every screen is watching, and what it still has to be sent."""

from collections import defaultdict

from quote import Quote


class Screen:
    def __init__(self) -> None:
        self.watching: set[str] = set()
        self.waiting: list[str] = []  # symbols, the longest waiting first
        self.sent: dict[str, Quote] = {}  # what it shows now


class Screens:
    def __init__(self) -> None:
        self._screens: defaultdict[str, Screen] = defaultdict(Screen)
        self._watchers: defaultdict[str, dict[str, Screen]] = defaultdict(dict)  # symbol, screen name
        self._latest: dict[str, Quote] = {}

    def watch(self, screen: str, symbol: str, quote: Quote) -> bool:
        watcher = self._screens[screen]
        if symbol in watcher.watching:
            return False
        watcher.watching.add(symbol)
        watcher.waiting.append(symbol)
        self._watchers[symbol][screen] = watcher
        self._latest[symbol] = quote
        return True

    def unwatch(self, screen: str, symbol: str) -> bool:
        watcher = self._screens[screen]
        if symbol not in watcher.watching:
            return False
        watcher.watching.remove(symbol)
        if symbol in watcher.waiting:
            watcher.waiting.remove(symbol)
        watcher.sent.pop(symbol, None)
        del self._watchers[symbol][screen]
        return True

    def show(self, symbol: str, quote: Quote) -> None:
        """The quote of this symbol may have changed."""
        if quote == self._latest.get(symbol):
            return
        self._latest[symbol] = quote
        for watcher in self._watchers[symbol].values():
            if quote == watcher.sent.get(symbol):
                if symbol in watcher.waiting:
                    watcher.waiting.remove(symbol)
            elif symbol not in watcher.waiting:
                watcher.waiting.append(symbol)

    def take(self, screen: str, count: int) -> list[Quote]:
        """The next quotes to send to this screen."""
        watcher = self._screens[screen]
        quotes = []
        while watcher.waiting and len(quotes) < count:
            symbol = watcher.waiting.pop(0)
            watcher.sent[symbol] = self._latest[symbol]
            quotes.append(self._latest[symbol])
        return quotes
