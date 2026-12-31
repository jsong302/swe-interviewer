from functools import lru_cache


class Order:
    def __init__(self, order_id, symbol, quantity):
        self.order_id = order_id
        self.symbol = symbol
        self.quantity = quantity
        self.fills = []

    @lru_cache(maxsize=None)
    def value_at(self, price):
        return self.quantity * price


class Fill:
    def __init__(self, order, quantity, price):
        self.order = order
        self.quantity = quantity
        self.price = price


def on_fill(book, order_id, quantity, price):
    order = book[order_id]
    order.fills.append(Fill(order, quantity, price))
    if sum(fill.quantity for fill in order.fills) >= order.quantity:
        del book[order_id]
