# stage: 1
from functools import total_ordering


@total_ordering
class Price:
    """A price of `ticks` steps, where each step is worth `step` cents."""

    def __init__(self, ticks, step):
        self.ticks = ticks
        self.step = step

    def cents(self):
        return self.ticks * self.step

    def __eq__(self, other):
        if not isinstance(other, Price):
            return NotImplemented
        return (self.ticks, self.step) == (other.ticks, other.step)

    def __lt__(self, other):
        if not isinstance(other, Price):
            return NotImplemented
        return self.cents() < other.cents()

    def __hash__(self):
        return hash((self.ticks, self.step))


# The code below connects your work to the tests. Leave it as it is.
def run(orders):
    prices = [Price(ticks, step) for ticks, step, _ in orders]
    book = {}
    for price, (_, _, size) in zip(prices, orders):
        book[price] = book.get(price, 0) + size

    def answer(compare):
        try:
            return compare()
        except (AttributeError, TypeError) as error:
            return type(error).__name__

    first, last, nothing = prices[0], prices[-1], None
    return {
        "levels": [[price.cents(), book[price]] for price in sorted(book)],
        "first and last": {
            "==": answer(lambda: first == last),
            "<": answer(lambda: first < last),
            "<=": answer(lambda: first <= last),
            ">": answer(lambda: first > last),
            ">=": answer(lambda: first >= last),
        },
        "first == None": answer(lambda: first == nothing),
        "first == its cents": answer(lambda: first == first.cents()),
    }
