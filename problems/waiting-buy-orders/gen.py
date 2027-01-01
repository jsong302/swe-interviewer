def gen(stage, rng):
    count = rng.randint(2, 4)
    ids = rng.sample(rng.choice((range(1, 10), range(998, 1006))), count)
    prices, times = rng.choice(((500, 510), (480, 490, 500))), rng.choice(((10,), (10, 20)))
    calls = [["add", [i, rng.choice(prices), rng.choice(times)]] for i in ids]
    for _ in range(rng.randint(1, 3)):
        i = rng.choice(ids)
        if rng.random() < 0.6:
            calls.append(["reprice", [i, rng.choice(prices), rng.choice(times)]])
        else:
            calls.append(["cancel", [i]])
    calls.append(["ids", []])
    return {"init": [], "calls": calls}
