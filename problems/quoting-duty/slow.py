# stage: 1
# Adds up every order again between each pair of neighbouring times.
def credit(bids, asks, halts, depth, shortest):
    times = sorted({t for row in bids + asks + halts for t in row[:2]})
    total, began = 0, None
    for t in times:
        quoting = (
            sum(size for start, end, size in bids if start <= t < end) >= depth
            and sum(size for start, end, size in asks if start <= t < end) >= depth
            and not any(start <= t < end for start, end in halts)
        )
        if quoting and began is None:
            began = t
        elif not quoting and began is not None:
            total += t - began if t - began >= shortest else 0
            began = None
    return total
