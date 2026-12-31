"""One trade between two members, as of its latest version."""

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum


class Status(Enum):
    COUNTS = "counts"
    ON_HOLD = "on hold"  # may count again later
    CANCELLED = "cancelled"  # never counts again


@dataclass(frozen=True)
class Trade:
    id: str
    buyer: str
    seller: str
    symbol: str
    qty: int
    price: int
    version: int = 1
    status: Status = Status.COUNTS

    @property
    def value(self) -> int:
        return self.qty * self.price

    def amended(self, version: int, qty: int, price: int) -> Trade:
        return replace(self, version=version, qty=qty, price=price)

    def now(self, status: Status) -> Trade:
        return replace(self, status=status)
