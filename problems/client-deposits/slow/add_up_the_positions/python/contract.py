from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from product import Product

if TYPE_CHECKING:
    from account import Account


@dataclass(eq=False)
class Contract:
    """One contract, its latest price and who holds it."""

    product: Product
    price: int
    expired: bool = False
    holders: dict[Account, int] = field(default_factory=dict)  # the lots of each client who has any

    def hold(self, account: Account, lots: int) -> None:
        if lots != 0:
            self.holders[account] = lots
        else:
            self.holders.pop(account, None)

    def move_to(self, price: int) -> None:
        self.price = price
