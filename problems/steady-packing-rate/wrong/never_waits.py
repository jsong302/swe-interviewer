# stage: 1
# Adds up the minutes of work and checks the arrivals only against the deadline.
from bisect import bisect_left


def lowest_rate(sizes, arrivals, deadline):
    def in_time(rate):
        return sum((size + rate - 1) // rate for size in sizes) <= deadline

    top = max(sizes)
    if arrivals[-1] >= deadline or not in_time(top):
        return -1
    return 1 + bisect_left(range(1, top), True, key=in_time)
