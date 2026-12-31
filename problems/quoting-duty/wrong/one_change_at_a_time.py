# stage: 1
# Checks after every single change, so a replacement at the same moment breaks the stretch.
def credit(bids, asks, halts, depth, shortest):
    changes = []
    for side, orders in enumerate((bids, asks)):
        for start, end, size in orders:
            changes += [(start, side, size), (end, side, -size)]
    for start, end in halts:
        changes += [(start, 2, 1), (end, 2, -1)]
    live, total, began = [0, 0, 0], 0, None
    for time, kind, amount in sorted(changes):
        live[kind] += amount
        quoting = live[0] >= depth and live[1] >= depth and not live[2]
        if quoting and began is None:
            began = time
        elif not quoting and began is not None:
            total += time - began if time - began >= shortest else 0
            began = None
    return total
