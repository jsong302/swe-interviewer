# stage: 1
# Waits for the last batch only, and forgets that earlier waits push later batches back.
from bisect import bisect_left


def lowest_rate(sizes, arrivals, deadline):
    def in_time(rate):
        minutes = [(size + rate - 1) // rate for size in sizes]
        return max(sum(minutes), arrivals[-1] + minutes[-1]) <= deadline

    top = max(sizes)
    if not in_time(top):
        return -1
    return 1 + bisect_left(range(1, top), True, key=in_time)
