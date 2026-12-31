"""Changes that arrived before the trade they belong to."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Change:
    version: int
    cancel: bool = False
    qty: int = 0
    price: int = 0


class EarlyChanges:
    def __init__(self) -> None:
        self._latest: dict[str, Change] = {}

    def keep(self, trade_id: str, change: Change) -> None:
        kept = self._latest.get(trade_id)
        if kept is None or change.version > kept.version:
            self._latest[trade_id] = change

    def take(self, trade_id: str) -> Change | None:
        """The latest change for this trade, if there is one. It is not kept any longer."""
        return self._latest.pop(trade_id, None)
