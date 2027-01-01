from contract import Contract
from position import Position
from product import Product


class Account:
    """The money and the positions of one client. Worth and need are always up to date."""

    def __init__(self, client: str, number: int) -> None:
        self.client = client
        self.number = number  # in the order added
        self.worth = 0
        self.need = 0
        self._positions: dict[Product, Position] = {}

    def pay(self, amount: int) -> None:
        """Money in, or out if the amount is below zero."""
        self.worth += amount

    def trade(self, contract: Contract, lots: int, price: int) -> None:
        product = contract.product
        position = self._positions.setdefault(product, Position(product))
        before = contract.holders.get(self, 0)
        self.need -= position.need()
        position.change(before, before + lots)
        self.need += position.need()
        contract.hold(self, before + lots)
        self.worth += lots * (contract.price - price)
