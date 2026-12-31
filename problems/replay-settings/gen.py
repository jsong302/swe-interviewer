NAMES = ("limit", "speed", "delay", "seen")


def gen(stage, rng):
    def some(most):
        value = lambda: None if rng.random() < 0.2 else rng.randint(0, 9)
        return {name: value() for name in rng.sample(NAMES, rng.randint(0, most))}

    blocks = [[some(2), some(2) if rng.random() < 0.6 else {}] for _ in range(rng.choice((1, 1, 2, 3)))]
    return {"args": [some(3), blocks, rng.choice(("finished", "finished", "failed", "stopped"))]}
