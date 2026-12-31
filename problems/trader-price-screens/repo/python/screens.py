"""Knows what every screen is watching, and what it still has to be sent."""

from quote import Quote


class Screens:
    def __init__(self) -> None:
        self._watching: dict[str, list[str]] = {}  # symbols of each screen
        self._waiting: dict[str, list[str]] = {}  # symbols that each screen has to be sent
        self._latest: dict[str, Quote] = {}
        self._sent: dict[str, Quote] = {}

    def watch(self, screen: str, symbol: str, quote: Quote) -> bool:
        watching = self._watching.setdefault(screen, [])
        if symbol in watching:
            return False
        watching.append(symbol)
        self._latest[symbol] = quote
        self._waiting.setdefault(screen, []).append(symbol)
        return True

    def unwatch(self, screen: str, symbol: str) -> bool:
        if symbol not in self._watching.get(screen, []):
            return False
        self._watching[screen].remove(symbol)
        if symbol in self._waiting[screen]:
            self._waiting[screen].remove(symbol)
        return True

    def show(self, symbol: str, quote: Quote) -> None:
        """The quote of this symbol may have changed."""
        self._latest[symbol] = quote
        for screen, watching in self._watching.items():
            if symbol not in watching:
                continue
            waiting = self._waiting[screen]
            if quote == self._sent.get(symbol):
                if symbol in waiting:
                    waiting.remove(symbol)
            elif symbol not in waiting:
                waiting.append(symbol)

    def take(self, screen: str, count: int) -> list[Quote]:
        """The next quotes to send to this screen."""
        waiting = self._waiting.get(screen, [])
        symbols, waiting[:count] = waiting[:count], []
        for symbol in symbols:
            self._sent[symbol] = self._latest[symbol]
        return [self._latest[symbol] for symbol in symbols]
