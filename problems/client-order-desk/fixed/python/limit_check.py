"""Decides whether a client may add shares to the market."""

from exposure import Exposure
from order import Side


class LimitCheck:
    def __init__(self, exposure: Exposure) -> None:
        self._exposure = exposure
        self._limits: dict[str, int] = {}

    def set(self, client: str, limit: int) -> None:
        self._limits[client] = limit

    def allows(self, client: str, symbol: str, side: Side, shares: int) -> bool:
        increase = self._exposure.increase(client, symbol, side, shares)
        return increase <= 0 or self._exposure.of(client) + increase <= self._limits.get(client, 0)
