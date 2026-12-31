def gen(stage, rng):
    names = rng.sample(range(1, 10), rng.choice((1, 2, 3, 4, 4, 5, 5)))
    if rng.random() < 0.1:
        names[0] = 1_000_000_000
    songs = [rng.choice(names) for _ in range(rng.choice((1, 4, 8, 12, 18)))]
    return {"args": [songs, min(rng.choice((1, 2, 2, 3, 3, 4, 5)), rng.randint(1, len(names) + 1))]}


def large(stage, rng):
    """New songs for a long time, then only known ones, then one song again and again, then new songs once more."""
    k = 35_000
    names = rng.sample(range(1, 1_000_000_001), 80_000)
    usual = names[k : 2 * k]
    songs = names[: 2 * k] + usual + usual[:15_000]
    songs += [songs[-1]] * 70_000 + names[2 * k :]
    return {"args": [songs, k]}
