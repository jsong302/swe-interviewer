# stage: 1
from itertools import islice


def batches(orders, limit):
    """Groups orders that arrive one by one: one symbol and about `limit` shares in each batch."""
    batch, shares = [], 0
    for order in orders:
        symbol, size = order
        if batch and batch[-1][0] != symbol:
            yield batch
            batch, shares = [], 0
        batch.append(order)
        shares += size
        if shares >= limit:
            yield batch
            batch.clear()
            shares = 0
    if batch:
        yield batch


# The code below connects your work to the tests. Leave it as it is.
def run(orders, limit, wanted):
    read = 0

    def arriving():
        nonlocal read
        for order in orders:
            read += 1
            yield order

    made = batches(arriving(), limit)
    report = [["at the start", read]]
    for batch in islice(made, wanted):
        report.append([batch, read])
    return report
