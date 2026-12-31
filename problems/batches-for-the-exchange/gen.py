def gen(stage, rng):
    symbols = rng.choice((("AB",), ("AB", "CD"), ("AB", "CD")))
    symbol, orders = symbols[0], []
    for _ in range(rng.choice((0, 2, 3, 4, 5, 6, 7))):
        if rng.random() < 0.35:
            symbol = rng.choice(symbols)
        orders.append([symbol, rng.randint(1, 6)])
    return {"args": [orders, rng.randint(2, 9), rng.choice((0, 1, 2, 3, 9, 9))]}
