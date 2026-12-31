# stage: 1
# Among equal totals, takes the run that ends first and not the shortest one.
def best_run(results):
    if not results:
        return []
    # The best runs that end today, as (total, first day). Of two tuples with the
    # same total, max() takes the later first day, which is the shorter run.
    full = reduced = (results[0], 0)  # every day counts, and at most one is left out
    best = (*reduced, 0)
    for day in range(1, len(results)):
        result = results[day]
        before = full
        full = max((before[0] + result, before[1]), (result, day))
        reduced = max((reduced[0] + result, reduced[1]), before, full)  # `before` leaves today out
        total, first = reduced
        if total > best[0]:
            best = (total, first, day)
    return list(best)
