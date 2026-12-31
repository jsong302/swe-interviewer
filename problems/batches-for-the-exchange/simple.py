def run(orders, limit, wanted):
    # Find where every batch starts and stops by position, and work out what must have been read.
    report, start = [["at the start", 0]], 0
    while start < len(orders) and len(report) <= wanted:
        stop = start + 1
        while stop < len(orders) and orders[stop][0] == orders[start][0] and sum(s for _, s in orders[start:stop]) < limit:
            stop += 1
        full = sum(s for _, s in orders[start:stop]) >= limit
        report.append([orders[start:stop], stop if full else min(stop + 1, len(orders))])
        start = stop
    return report
