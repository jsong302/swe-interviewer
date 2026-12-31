# stage: 1
# Starts a run on every day and makes it longer, with its total and its worst day at hand.
def best_run(results):
    best = None
    for first in range(len(results)):
        total, worst = 0, results[first]
        for last in range(first, len(results)):
            total += results[last]
            worst = min(worst, results[last])
            earned = total if last == first else max(total, total - worst)
            if best is None or earned > best[0] or earned == best[0] and last - first < best[2] - best[1]:
                best = (earned, first, last)
    return list(best or ())
