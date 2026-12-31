def gen(stage, rng):
    most = rng.choice((1, 3, 9))
    unit = 100_000_000 if rng.random() < 0.1 else 1
    low, high = rng.choice(((-most, most), (-most, most), (-most, most), (-most, -1), (0, most)))
    return {"args": [[rng.randint(low, high) * unit for _ in range(rng.choice((0, 1, 2, 3, 5, 8, 8, 12, 12)))]]}


def large(stage, rng):
    top = 1_000_000_000
    results = [rng.randint(-600_000_000, top) for _ in range(200_000)]
    for day in rng.sample(range(len(results)), 40):  # heavy losses, which cut the days into long runs
        results[day] = -top
    return {"args": [results]}
