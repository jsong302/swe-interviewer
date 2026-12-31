# stage: 1
# Starts at the lowest rate that could be enough if no time were lost, and goes up by one.
def lowest_rate(sizes, arrivals, deadline):
    for rate in range(max(1, (sum(sizes) + deadline - 1) // deadline), max(sizes) + 1):
        now = 0
        for size, arrival in zip(sizes, arrivals):
            now = max(now, arrival) + (size + rate - 1) // rate
        if now <= deadline:
            return rate
    return -1
