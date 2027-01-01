from contract import Contract
from product import Product


class Position:
    """What one client holds in the contracts of one product."""

    def __init__(self, product: Product) -> None:
        self._product = product
        self._lots: dict[Contract, int] = {}
        self._paid = 0  # for everything bought, less what was received for everything sold

    def trade(self, contract: Contract, lots: int, price: int) -> None:
        held = self._lots.pop(contract, 0) + lots
        if held != 0:
            self._lots[contract] = held
        self._paid += lots * price

    @property
    def is_empty(self) -> bool:
        return not self._lots

    def result(self) -> int:
        """What the client has gained, or lost if it is below zero, at the latest prices."""
        return sum(lots * contract.price for contract, lots in self._lots.items()) - self._paid

    def need(self) -> int:
        bought = sum(lots for lots in self._lots.values() if lots > 0)
        sold = -sum(lots for lots in self._lots.values() if lots < 0)
        return self._product.need(bought, sold)
