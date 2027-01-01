size = 10


class Order:
    size = 3
    parts = [size * n for n in range(size)]

    def total(self):
        return size + self.size


def count(prices):
    seen = 0

    def note(price):
        nonlocal seen
        size = price
        seen += size

    for price in prices:
        note(price)
    return [price for price in (7, 8)], price, seen


def share(price):
    error = "none"
    try:
        part = 100 // price
    except ZeroDivisionError as error:
        part = 0
    return part, error


print(Order.parts, Order().total())
print(count([1, 2]), size)
for price in (5, 0):
    try:
        print(share(price))
    except NameError as problem:
        print(type(problem).__name__)
