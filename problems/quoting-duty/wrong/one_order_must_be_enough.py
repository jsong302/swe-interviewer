# stage: 1
from collections import defaultdict

BID, ASK, HALT = range(3)


def credit(bids, asks, halts, depth, shortest):
    changes = defaultdict(lambda: [0, 0, 0])  # time -> change in bid size, ask size and halts
    for side, orders in ((BID, bids), (ASK, asks)):
        for start, end, size in orders:
            if size < depth:
                continue
            changes[start][side] += size
            changes[end][side] -= size
    for start, end in halts:
        changes[start][HALT] += 1
        changes[end][HALT] -= 1

    bid = ask = halted = total = 0
    began = None  # when the current stretch began
    for time in sorted(changes):
        bid_change, ask_change, halt_change = changes[time]
        bid += bid_change
        ask += ask_change
        halted += halt_change
        quoting = bid >= depth and ask >= depth and not halted
        if quoting and began is None:
            began = time
        elif not quoting and began is not None:
            if time - began >= shortest:
                total += time - began
            began = None
    return total
