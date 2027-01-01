def gen(stage, rng):
    width = rng.choice((2, 3, 4, 5, 10, 25))
    prices = [rng.randint(-4 * width, 3 * width) for _ in range(rng.randint(2, 4))]
    prices.append(-width * rng.randint(1, 4))  # the lowest price of a level
    prices.append(-width * rng.randint(0, 3) - rng.randint(1, width - 1))  # inside a level below zero
    rng.shuffle(prices)
    return {"args": [prices, width]}
