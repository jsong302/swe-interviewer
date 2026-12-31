def gen(stage, rng):
    letters = rng.choice(("AB", "AB", "A1", "B.", "A.1"))

    def symbol(shortest):
        return "".join(rng.choice(letters) for _ in range(rng.randint(shortest, 3)))

    lines, live, patterns = [], [], []
    for number in range(1, rng.choice((2, 5, 8, 12, 16)) + 1):
        kind = rng.random()
        if kind < 0.5:
            pattern = symbol(0) + "*" if rng.random() < 0.65 else symbol(1)
            if patterns and rng.random() < 0.3:
                pattern = rng.choice(patterns)
            patterns.append(pattern)
            lines.append(f"ADD {number} {pattern} {rng.choice(('asia', 'bonds', 'cash', 'etf', 'tech'))}")
            live.append(number)
        elif kind < 0.7 and live:
            lines.append(f"REMOVE {live.pop(rng.randrange(len(live)))}")
        else:
            lines.append(f"ASK {symbol(1)}")
    return {"args": [lines + [f"ASK {symbol(1)}"]]}


def large(stage, rng):
    letters = "ABCD0123456789."

    def symbol(shortest):
        return "".join(rng.choices(letters, k=rng.randint(shortest, 20)))

    lines, popular = [], [symbol(12) for _ in range(500)]

    def add(pattern):
        lines.append(f"ADD {len(lines) + 1} {pattern} d{rng.randint(1, 40)}")
        return len(lines)

    def ask():
        kind = rng.random()
        start = "AB" if kind < 0.2 else "CD" if kind < 0.7 else rng.choice(popular)
        lines.append(f"ASK {start}{symbol(1)}"[: 4 + rng.randint(8, 20)])

    for _ in range(10_000):
        start = rng.choice(popular)
        add(start[: rng.randint(3, len(start))] + "*" if rng.random() < 0.5 else symbol(8))
    # Two patterns have very many rules. One loses them from the middle, the other from the newest back.
    middle, newest = [add("AB*") for _ in range(110_000)], [add("CD*") for _ in range(15_000)]
    while len(newest) > 100:
        lines.append(f"REMOVE {newest.pop()}")
    half = len(middle) // 2
    before, after = middle[:half], middle[half:][::-1]
    while len(after) > half // 2:
        for side in (before, after):
            lines.append(f"REMOVE {side.pop()}")
        ask()
    while len(lines) < 240_000:
        ask()
    return {"args": [lines]}
