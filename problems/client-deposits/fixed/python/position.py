from product import Product


class Position:
    """How many lots one client has bought and sold in one product."""

    def __init__(self, product: Product) -> None:
        self._product = product
        self._bought = 0
        self._sold = 0

    def change(self, before: int, after: int) -> None:
        """The lots in one of the contracts have changed."""
        self._bought += max(after, 0) - max(before, 0)
        self._sold += max(-after, 0) - max(-before, 0)

    def need(self) -> int:
        return self._product.need(self._bought, self._sold)
