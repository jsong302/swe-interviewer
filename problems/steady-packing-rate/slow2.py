# stage: 1
# Starts at a better lower bound, which knows when the parts arrive, and goes up by one.
def lowest_rate(sizes, arrivals, deadline):
    if arrivals[-1] >= deadline:
        return -1
    parts, start = 0, 1
    for size, arrival in zip(reversed(sizes), reversed(arrivals)):  # the parts from here on must fit into the time that is left
        parts += size
        start = max(start, -(-parts // (deadline - arrival)))
    for rate in range(start, max(sizes) + 1):
        now = 0
        for size, arrival in zip(sizes, arrivals):
            now = max(now, arrival) + (size + rate - 1) // rate
        if now <= deadline:
            return rate
    return -1
