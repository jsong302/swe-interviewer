def credit(bids, asks, halts, depth, shortest):
    last = max([row[1] for row in bids + asks + halts], default=0)
    total = run = 0
    for t in range(last + 1):  # one millisecond at a time; nothing is live at `last`
        bid = sum(size for start, end, size in bids if start <= t < end)
        ask = sum(size for start, end, size in asks if start <= t < end)
        if bid >= depth and ask >= depth and not any(start <= t < end for start, end in halts):
            run += 1
        else:
            total += run if run >= shortest else 0
            run = 0
    return total
