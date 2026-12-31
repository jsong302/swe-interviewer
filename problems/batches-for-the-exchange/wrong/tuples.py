# stage: 1
from itertools import islice


def batches(orders, limit):
    """Groups orders that arrive one by one: one symbol and about `limit` shares in each batch."""
    batch, shares = [], 0
    for order in orders:
        symbol, size = order
        if batch and batch[-1][0] != symbol:
            yield tuple(batch)
            batch, shares = [], 0
        batch.append(order)
        shares += size
        if shares >= limit:
            yield tuple(batch)
            batch, shares = [], 0
    if batch:
        yield tuple(batch)


# The code below connects your work to the tests. Leave it as it is.
def run(orders, limit, wanted):
    read = 0

    class Arriving:
        def __iter__(self):
            nonlocal read
            for order in orders:
                read += 1
                yield order

    made = batches(Arriving(), limit)
    report = [["at the start", read]]
    for batch in islice(made, wanted):
        if not all(isinstance(x, list) for x in [batch, *batch]):
            raise TypeError("a batch must be a list of orders, and an order must be a list")
        report.append([batch, read])
    return report
