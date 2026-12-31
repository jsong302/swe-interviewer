"""All trades by id, also those that do not count at the moment."""

from trade import Trade


class TradeStore:
    def __init__(self) -> None:
        self._trades: dict[str, Trade] = {}

    def find(self, trade_id: str) -> Trade | None:
        return self._trades.get(trade_id)

    def put(self, trade: Trade) -> None:
        """Adds a trade, or replaces an earlier version of it."""
        self._trades[trade.id] = trade
