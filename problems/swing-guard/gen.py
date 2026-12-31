def gen(stage, rng):
    now, price = rng.randint(0, 5), rng.randint(5, 20)
    times, prices = [], []
    for _ in range(rng.choice((0, 1, 5, 10, 20, 30))):
        times.append(now)
        prices.append(price)
        now += rng.choice((1, 1, 2, 3, 6))
        price = max(1, price + rng.randint(-3, 3))
    return {"args": [times, prices, rng.randint(1, 10), rng.randint(1, 8), rng.choice((0, 1, 3, 6, 10))]}


def large(stage, rng):
    times, prices, price = [], [], 900_000
    for i in range(200_000):
        times.append(1000 + 2 * i + rng.randint(0, 1))
        if i % 39_000 == 38_999:
            price += 50_000
        else:
            price -= rng.randint(0, 2)
        prices.append(price)
    return {"args": [times, prices, 50_000, 40_000, 1_000]}
