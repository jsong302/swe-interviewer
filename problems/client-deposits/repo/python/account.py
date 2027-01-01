from contract import Contract
from position import Position
from product import Product


class Account:
    """The money and the positions of one client."""

    def __init__(self, client: str) -> None:
        self.client = client
        self._cash = 0
        self._positions: dict[Product, Position] = {}

    def pay(self, amount: int) -> None:
        """Money in, or out if the amount is below zero."""
        self._cash += amount

    def trade(self, contract: Contract, lots: int, price: int) -> None:
        product = contract.product
        position = self._positions.setdefault(product, Position(product))
        position.trade(contract, lots, price)
        if position.is_empty:
            del self._positions[product]

    def worth(self) -> int:
        return self._cash + sum(position.result() for position in self._positions.values())

    def need(self) -> int:
        return sum(position.need() for position in self._positions.values())
