def gen(stage, rng):
    capital = rng.choice((0, 3, 6, 10, 15))
    most = rng.choice((3, 9))  # small gains give many equal totals
    unit = 100_000_000 if rng.random() < 0.1 else 1
    scale = 100 if rng.random() < 0.1 else 1  # sometimes a lot of capital for a small gain
    strategies = []
    for _ in range(rng.randint(0, 5)):
        options = [[rng.randint(1, 8) * scale, rng.randint(1, most) * unit] for _ in range(rng.choice((0, 1, 2, 2, 3, 3, 4)))]
        if options and rng.random() < 0.2:
            options.append(list(rng.choice(options)))
        strategies.append(options)
    return {"args": [capital * scale, strategies]}


def large(stage, rng):
    strategies = []
    counts = [10] * 50 + [5] * 80 + [2] * 50 + [0] * 20  # 200 strategies with 1,000 sizes in all
    rng.shuffle(counts)
    for count in counts:
        options = []
        for _ in range(count):
            size = rng.randint(1, 80)
            options.append([size, size * 10_000_000 + rng.randint(1, 200_000_000)])
        strategies.append(options)
    strategies[counts.index(10)][9] = [80, 1_000_000_000]
    return {"args": [2_000, strategies]}
