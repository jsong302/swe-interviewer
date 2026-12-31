def gen(stage, rng):
    orders = []
    for _ in range(rng.randint(1, 5)):
        step = rng.choice((1, 5, 10, 25))
        ticks = rng.choice((10, 20, 25, 50)) // step if rng.random() < 0.5 else rng.randint(1, 12)
        orders.append([max(1, ticks), step, rng.randint(1, 9)])
    if rng.random() < 0.3:  # the last one is often worth the same as the first
        ticks, step, _ = orders[0]
        orders.append([ticks * step, 1, rng.randint(1, 9)])
    return {"args": [orders]}
