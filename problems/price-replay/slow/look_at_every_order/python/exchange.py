from dataclasses import dataclass

from bar import Bar
from book import Book
from order import Order
from side import Side


@dataclass(frozen=True)
class Trade:
    order: Order
    quantity: int
    price: int

    def __str__(self) -> str:
        return f"{self.order.number} {self.quantity} {self.price}"


class Exchange:
    """Works out what the orders of one symbol trade in a bar."""

    def __init__(self, share: int) -> None:
        self._share = share

    def match(self, book: Book, bar: Bar) -> list[Trade]:
        trades = []
        for side in Side:
            available = bar.volume * self._share // 100
            for order in book.open_orders(side, bar):
                price = order.price_in(bar)
                if price is None or available == 0:
                    break
                quantity = min(order.left, available)
                order.traded += quantity
                available -= quantity
                trades.append(Trade(order, quantity, price))
        return trades
