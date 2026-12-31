from collections import defaultdict
from itertools import pairwise


def opening(buys, sells, last):
    changes = defaultdict(lambda: [0, 0])  # price -> change in shares wanted and shares offered
    for limit, size in buys:
        changes[limit + 1][0] -= size  # one tick above its limit, a buyer drops out
    for limit, size in sells:
        changes[limit][1] += size

    wanted, offered = sum(size for _, size in buys), 0
    best, result = (0, 0, 0), [0, 0]
    for low, after in pairwise(sorted(changes)):
        wanted += changes[low][0]
        offered += changes[low][1]
        # Every price from `low` up to `after - 1` gives the same trade, so take the one closest to `last`.
        price = min(max(last, low), after - 1)
        volume = min(wanted, offered)
        rank = (volume, -abs(wanted - offered), -abs(price - last))
        if volume and rank > best:
            best, result = rank, [price, volume]
    return result
