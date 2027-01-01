SIZES = (0, 1, 2, 50, 99, 100, 101, -5)
VALUES = {"size": SIZES, "price": (9, 10, 11, 700, 4999, 5000, 5001), "shown": SIZES}


def gen(stage, rng):
    count = rng.randint(1, 3)
    steps = []
    for _ in range(rng.randint(2, 7)):
        field = rng.choice(("size", "price", "shown"))
        value = None if rng.random() < 0.45 else rng.choice(VALUES[field])
        steps.append([rng.randrange(count), field, value])
    return {"args": [count, steps]}
