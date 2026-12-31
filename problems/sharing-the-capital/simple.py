from itertools import product


def share_capital(capital, strategies):
    """Tries every choice."""
    ranked = []
    for taken in product(*(range(-1, len(options)) for options in strategies)):
        rows = [options[k] for options, k in zip(strategies, taken) if k >= 0]
        used = sum(size for size, _ in rows)
        if used <= capital:
            ranked.append((-sum(gain for _, gain in rows), used, list(taken)))
    gain, _, taken = min(ranked)
    return [-gain, *taken]
