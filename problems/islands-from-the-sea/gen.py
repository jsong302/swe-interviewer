def gen(stage, rng):
    rows, cols = rng.randint(1, 4), rng.choice((1, 2, 3, 4, 5, 6))
    everything = [[r, c] for r in range(rows) for c in range(cols)]
    rng.shuffle(everything)
    cells = everything[: rng.randint(1, 12)]
    if rng.random() < 0.4:  # some cells come up again
        cells.insert(rng.randint(1, len(cells)), list(rng.choice(cells)))
    return {"args": [rows, cols, cells]}


def large(stage, rng):
    side = 1_000_000_000
    cells = []
    # One island grows in all four directions from a corner of the map: a cell two steps away, then the one between.
    far = {(0, 1): 0, (1, 0): 0, (0, -1): 0, (-1, 0): 0}
    middle = side // 2
    cells.append([middle, 0])
    for i in range(30_000):
        down, right = list(far)[i % 4]
        far[down, right] += 2
        for reach in (far[down, right], far[down, right] - 1):
            cells.append([middle + down * reach, right * reach % side])
    # Then single cells beside the oldest part of each arm.
    for i in range(28_000):
        down, right = list(far)[i % 4]
        along, side_step = 2 + i // 8 * 2, 1 if i % 8 < 4 else -1
        cells.append([middle + down * along + right * side_step, (right * along + down * side_step) % side])
    # Then a crowded square in the far corner, in random order and with a few cells that come up again.
    square = [[side - 1 - r, (c - 55) % side] for r in range(110) for c in range(110)]
    cells += rng.sample(square, 10_000)
    cells += [list(rng.choice(cells)) for _ in range(1_000)]
    cells += [[rng.randrange(side), rng.randrange(side)] for _ in range(100_000 - len(cells))]
    return {"args": [side, side, cells]}
