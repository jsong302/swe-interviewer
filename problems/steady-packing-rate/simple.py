def lowest_rate(sizes, arrivals, deadline):
    if max(sizes) > 1000 or deadline > 1000:  # the few fixed cases with large numbers: count minutes from the end of the list backwards
        return huge(sizes, arrivals, deadline)
    for rate in range(1, max(sizes) + 1):
        left, batch = list(sizes), 0
        for minute in range(deadline):  # one minute at a time
            if batch < len(left) and arrivals[batch] <= minute:
                left[batch] -= rate
                batch += left[batch] <= 0
        if batch == len(left):
            return rate
    return -1


def huge(sizes, arrivals, deadline):
    """Every run of batches from one arrival to the end must fit into the time after that arrival."""

    def fits(rate):
        need = 0
        for size, arrival in reversed(list(zip(sizes, arrivals))):
            need += -(-size // rate)
            if arrival + need > deadline:
                return False
        return True

    rate = 0
    for step in (2**k for k in range(31, -1, -1)):
        if not fits(rate + step):
            rate += step
    return rate + 1 if rate < max(sizes) else -1
