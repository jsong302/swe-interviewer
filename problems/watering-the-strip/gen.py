MOST = 2_000_000_000


def gen(stage, rng):
    length = rng.choice((3, 5, 10, 14, 20, 20))
    strength = rng.choice((2, 3, 4, 6))
    sprinklers = [[rng.randint(0, length), rng.randint(0, strength)] for _ in range(rng.choice((1, 3, 5, 7, 9)))]
    if rng.random() < 0.6:  # close a gap, so that not too many strips stay dry
        wet = 0
        while wet < length and len(sprinklers) < 10:
            reach = rng.randint(1, strength)
            sprinklers.append([min(length, wet + reach), reach])
            wet += 2 * reach
    rng.shuffle(sprinklers)
    if rng.random() < 0.15:  # the same picture on a very long strip
        scale = MOST // length
        length, sprinklers = length * scale, [[position * scale, min(MOST, reach * scale)] for position, reach in sprinklers]
    return {"args": [length, sprinklers]}


def large(stage, rng):
    """Mostly weak sprinklers, so that more than half of them have to be on."""
    count = 200_000
    step = MOST // count
    sprinklers = [[min(MOST, i * step + rng.randrange(step)), rng.randint(step, 6 * step // 5)] for i in range(count - 2)]
    sprinklers += [[0, 2 * step], [MOST, 160_000_000]]
    rng.shuffle(sprinklers)
    return {"args": [MOST, sprinklers]}
