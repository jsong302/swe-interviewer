"""The trades that count, by id."""

from trade import Trade


class TradeStore:
    def __init__(self) -> None:
        self._trades: dict[str, Trade] = {}

    def find(self, trade_id: str) -> Trade | None:
        return self._trades.get(trade_id)

    def put(self, trade: Trade) -> None:
        """Adds a trade, or replaces an earlier version of it."""
        self._trades[trade.id] = trade

    def remove(self, trade_id: str) -> None:
        del self._trades[trade_id]
