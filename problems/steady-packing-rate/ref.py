from bisect import bisect_left


def lowest_rate(sizes, arrivals, deadline):
    def in_time(rate):
        now = 0  # minutes that have passed
        for size, arrival in zip(sizes, arrivals):
            if arrival > now:
                now = arrival
            now += (size + rate - 1) // rate  # rounded up
        return now <= deadline

    top = max(sizes)  # one minute for each batch, so a higher rate gains nothing
    if not in_time(top):
        return -1
    return 1 + bisect_left(range(1, top), True, key=in_time)  # the first rate in time, or `top`
