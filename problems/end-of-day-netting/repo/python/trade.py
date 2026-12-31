"""One trade between two members, as of its latest version."""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Trade:
    id: str
    buyer: str
    seller: str
    symbol: str
    qty: int
    price: int
    version: int = 1

    @property
    def value(self) -> int:
        return self.qty * self.price

    def amended(self, version: int, qty: int, price: int) -> Trade:
        return replace(self, version=version, qty=qty, price=price)

    def opposite(self) -> Trade:
        """The trade that takes this one back."""
        return replace(self, qty=-self.qty)
