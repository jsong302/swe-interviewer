from contract import Contract
from position import Position
from product import Product


class Account:
    """The money and the positions of one client. The need is always up to date."""

    def __init__(self, client: str, number: int) -> None:
        self.client = client
        self.number = number  # in the order added
        self._cash = 0
        self.need = 0
        self._positions: dict[Product, Position] = {}
        self._lots: dict[Contract, int] = {}

    def pay(self, amount: int) -> None:
        """Money in, or out if the amount is below zero."""
        self._cash += amount

    def trade(self, contract: Contract, lots: int, price: int) -> None:
        product = contract.product
        position = self._positions.setdefault(product, Position(product))
        before = contract.holders.get(self, 0)
        self.need -= position.need()
        position.change(before, before + lots)
        self.need += position.need()
        contract.hold(self, before + lots)
        self._lots[contract] = before + lots
        if before + lots == 0:
            del self._lots[contract]
        self._cash -= lots * price

    @property
    def worth(self) -> int:
        return self._cash + sum(lots * contract.price for contract, lots in self._lots.items())
