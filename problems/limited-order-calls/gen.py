def gen(stage, rng):
    calls = []
    for _ in range(rng.randint(1, 7)):
        price, size = rng.randint(0, 20), rng.choice((0, 1, 2, 3, 5))
        name = rng.choice(("buy", "buy", "sell"))
        args, options = rng.choice((([price], {}), ([price, size], {}), ([price], {"size": size}), ([], {"size": size, "price": price})))
        if name == "sell" and rng.random() < 0.4:
            options = {"fee": rng.randint(1, 3), **options}
        calls.append([name, args, options])
    return {"args": [rng.choice((0, 1, 1, 2, 2, 3)), calls]}
