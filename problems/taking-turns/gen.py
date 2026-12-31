def gen(stage, rng):
    kinds, values, orders = [], [], 0
    for _ in range(rng.choice((0, 2, 6, 12, 20, 30))):
        r = rng.random()
        if not orders or r < 0.4:
            orders += 1
            kinds.append("ORDER")
            values.append(rng.choice((1, 2, 3, 5, 9)))
        elif r < 0.55:
            kinds.append("CANCEL")
            values.append(rng.randint(1, orders))
        else:
            kinds.append("TRADE")
            values.append(rng.choice((1, 2, 3, 4, 7, 15)))
    return {"args": [kinds, values]}


def large(stage, rng):
    kinds, values = [], []
    for _ in range(25_000):  # a deep queue to begin with
        kinds.append("ORDER")
        values.append(rng.choice((rng.randint(1, 40), rng.randint(1, 1_000_000_000))))
    orders = len(kinds)
    for i in range(75_000):
        r = rng.random()
        if r < 0.25:
            orders += 1
            kinds.append("ORDER")
            values.append(rng.choice((rng.randint(1, 40), rng.randint(1, 1_000_000_000))))
        elif r < 0.4:
            kinds.append("CANCEL")
            values.append(rng.randint(1, orders))
        else:
            kinds.append("TRADE")
            values.append(1_000_000_000 if i % 5_000 == 0 else rng.randint(1, 20_000))
    return {"args": [kinds, values]}
