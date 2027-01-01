def gen(stage, rng):
    ids = [f"a{n}" for n in range(1, rng.choice((6, 10, 16)) + 1)]
    prices = rng.sample(range(1, 10), rng.choice((1, 2, 3, 6)))
    readers = ["ann", "bob", "eve"][: rng.randint(1, 3)]
    size = rng.randint(1, 4)
    calls = [["add", [id, rng.choice(prices)]] for id in rng.sample(ids, len(ids) * 2 // 3)]
    for _ in range(rng.randint(4, 30)):
        r = rng.random()
        if r < 0.4:
            calls.append(["nextPage", [rng.choice(readers), size if rng.random() < 0.8 else rng.randint(1, 5)]])
        elif r < 0.7:
            calls.append(["remove", [rng.choice(ids)]])
        else:
            calls.append(["add", [rng.choice(ids), rng.choice(prices)]])
    calls += [["nextPage", [reader, 20]] for reader in readers]
    return {"init": [], "calls": calls}


def large(stage, rng):
    return None
