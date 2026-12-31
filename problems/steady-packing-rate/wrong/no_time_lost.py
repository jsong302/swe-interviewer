# stage: 1
# Rounds the total up instead of each batch, as if two batches could share a minute.
from bisect import bisect_left


def lowest_rate(sizes, arrivals, deadline):
    def in_time(rate):
        now = 0
        for size, arrival in zip(sizes, arrivals):
            now = max(now, arrival) + size / rate
        return now <= deadline

    top = max(sizes)
    if not in_time(top):
        return -1
    return 1 + bisect_left(range(1, top), True, key=in_time)
