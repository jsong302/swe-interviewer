def run(orders):
    worth = [ticks * step for ticks, step, _ in orders]
    levels = []
    for cents in range(min(worth), max(worth) + 1):
        if cents in worth:
            levels.append([cents, sum(size for w, (_, _, size) in zip(worth, orders) if w == cents)])
    a, b = worth[0], worth[-1]
    return {
        "levels": levels,
        "first and last": {"==": a == b, "<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b},
        "first == None": False,
        "first == its cents": False,
    }
