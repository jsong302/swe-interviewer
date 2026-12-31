# stage: 1
# Finds the best run that counts every day, and only then leaves its worst day out.
def best_run(results):
    if not results:
        return []
    run = best = (results[0], 0, 0)
    for day in range(1, len(results)):
        run = (run[0] + results[day], run[1], day) if run[0] > 0 else (results[day], day, day)
        if run[0] > best[0] or run[0] == best[0] and run[2] - run[1] < best[2] - best[1]:
            best = run
    total, first, last = best
    if last > first:
        total = max(total, total - min(results[first : last + 1]))
    return [total, first, last]
