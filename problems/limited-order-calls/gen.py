def gen(stage, rng):
    calls = []
    for _ in range(rng.randint(1, 7)):
        options = {} if rng.random() < 0.4 else {"size": rng.choice((0, 1, 2, 3, 5))}
        calls.append([rng.choice(("buy", "buy", "sell")), rng.randint(0, 20), options])
    return {"args": [rng.choice((0, 1, 1, 2, 2, 3)), calls]}
