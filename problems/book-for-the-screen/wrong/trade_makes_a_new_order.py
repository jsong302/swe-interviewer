# stage: 1
class Book:
    """All open orders, by side and price, in the order of their arrival."""

    def __init__(self):
        self.sides = {"buy": {}, "sell": {}}
        self.orders = {}

    def add(self, order_id, side, price, size):
        order = {"id": order_id, "size": size}
        self.orders[order_id] = side, price, order
        self.sides[side].setdefault(price, []).append(order)

    def trade(self, order_id, size):
        side, price, order = self.orders[order_id]
        orders = self.sides[side][price]
        place = [other["id"] for other in orders].index(order_id)
        orders[place] = {"id": order_id, "size": order["size"] - size}

    def cancel(self, order_id):
        side, price, order = self.orders.pop(order_id)
        orders = self.sides[side][price]
        orders[:] = [other for other in orders if other["id"] != order_id]
        if not self.sides[side][price]:
            del self.sides[side][price]

    def snapshot(self):
        return {
            side: {price: list(orders) for price, orders in levels.items()} for side, levels in self.sides.items()
        }


# The code below connects your work to the tests. Leave it as it is.
def lines(sides):
    return [
        f"{side} {price}: " + ", ".join(f"{order['id']}={order['size']}" for order in sides[side][price])
        for side in ("buy", "sell")
        for price in sorted(sides[side])
    ]


def run(actions):
    book, taken = Book(), []
    for name, *args in actions:
        if name == "snapshot":
            taken.append(book.snapshot())
        elif name == "mark":
            for levels in taken[-1].values() if taken else ():
                for orders in levels.values():
                    for order in orders:
                        order["size"] = 0
                    orders.append({"id": "old", "size": 0})
        elif name == "add":
            book.add(*args)
        elif name == "trade":
            book.trade(*args)
        else:
            book.cancel(*args)
    return {"snapshots": [lines(sides) for sides in taken], "book": lines(book.sides)}
