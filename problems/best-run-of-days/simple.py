def best_run(results):
    """Tries every run, and every day of it that could be left out."""
    ranked = []
    for first in range(len(results)):
        for last in range(first, len(results)):
            run = results[first : last + 1]
            totals = [sum(run)] + [sum(run[:i]) + sum(run[i + 1 :]) for i in range(len(run)) if len(run) > 1]
            ranked.append((-max(totals), last - first, first, last))
    if not ranked:
        return []
    total, _, first, last = min(ranked)
    return [-total, first, last]
