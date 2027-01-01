from order import Order


class Fees:
    """What the broker charges."""

    def __init__(self, rate: int, minimum: int) -> None:
        self._rate = rate
        self._minimum = minimum

    def charge(self, order: Order, quantity: int) -> int:
        """Adds the fee for shares that an order has just traded, and returns it."""
        fee = max(self._minimum, self._rate * quantity)
        order.fee += fee
        return fee
