"""Shares each client holds in each symbol. Below zero means sold short."""

from collections import defaultdict


class Positions:
    def __init__(self) -> None:
        self._held: defaultdict[str, defaultdict[str, int]] = defaultdict(lambda: defaultdict(int))

    def add(self, client: str, symbol: str, shares: int) -> None:
        self._held[client][symbol] += shares

    def of(self, client: str) -> dict[str, int]:
        """Every symbol the client has traded today, with the shares held."""
        return dict(self._held[client])

    def get(self, client: str, symbol: str) -> int:
        return self._held[client].get(symbol, 0)
