# stage: 1
# Among equal totals, compares the days that count and forgets the one that was left out.
def best_run(results):
    best = None
    for first in range(len(results)):
        for last in range(first, len(results)):
            run = results[first : last + 1]
            choices = [(sum(run), len(run))]
            if len(run) > 1:
                choices.append((sum(run) - min(run), len(run) - 1))
            for total, counted in choices:
                if best is None or total > best[0] or total == best[0] and counted < best[1]:
                    best = (total, counted, first, last)
    return [best[0], best[2], best[3]] if best else []
