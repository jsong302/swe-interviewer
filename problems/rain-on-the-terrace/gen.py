SIZE, HIGH = 400, 1_000_000_000


def gen(stage, rng):
    rows, cols = rng.choice(((3, 3), (3, 5), (5, 3), (4, 4), (4, 5), (6, 4), (5, 5), (5, 6), (1, 6), (6, 1), (2, 4), (4, 2)))
    top = rng.choice((3, 6, 9))
    heights = [[rng.randint(0, top) for _ in range(cols)] for _ in range(rows)]
    if rng.random() < 0.5:  # a high rim, so that the water inside matters
        for r in range(rows):
            for c in range(cols):
                if r in (0, rows - 1) or c in (0, cols - 1):
                    heights[r][c] = rng.randint(top - 1, top + 2)
    tiles = [[r, c] for r in range(rows) for c in range(cols)]
    return {"args": [heights, rng.sample(tiles, rng.choice((0, 0, 1, 2)))]}


def large(stage, rng):
    heights = [[HIGH] * SIZE for _ in range(SIZE)]
    winding_path(heights, rng, 1, 121)
    pool_with_many_ways_out(heights, rng, 123, 357)
    for r in range(359, SIZE - 1):  # rough ground with a few drains
        for c in range(1, SIZE - 1):
            heights[r][c] = rng.randint(0, HIGH)
    drains = [[r, c] for r in range(365, 395, 10) for c in range(20, SIZE, 60)]
    # Drains on top of the walls between the parts of the path. They are too high to take any water.
    drains += [[r, c] for r in range(1, 122) for c in range(1, SIZE - 1) if heights[r][c] == HIGH]
    return {"args": [heights, drains]}


def winding_path(heights, rng, top, bottom):
    """One long path with a turn at every second tile. Its only way out is at the start."""
    path = [(top - 1, 1)]
    for left in range(1, SIZE - 3, 4):  # one strip of three columns after another, down and up in turn
        strip = []
        for r in range(top, bottom + 1):
            if (r - top) % 2 == 0:
                strip += [(r, left), (r, left + 1), (r, left + 2)]
            else:
                strip.append((r, left + 2 if (r - top) % 4 == 1 else left))
        path += strip
        end = bottom if left % 8 == 1 else top
        if left + 4 < SIZE - 3:
            path.append((end, left + 3))
    for r, c in path:
        heights[r][c] = rng.randint(0, HIGH // 2)


def pool_with_many_ways_out(heights, rng, top, bottom):
    """A pool inside a wall, and a path round it. The further along the path, the lower the wall."""
    last = SIZE - 2
    path = [(top, c, top + 1, c) for c in range(1, last + 1)]
    path += [(r, last, r, last - 1) for r in range(top + 1, bottom + 1)]
    path += [(bottom, c, bottom - 1, c) for c in range(last - 1, 0, -1)]
    path += [(r, 1, r, 2) for r in range(bottom - 1, top + 1, -1)]
    heights[top][0] = 0  # the way out
    for r in range(top + 2, bottom - 1):
        for c in range(3, last - 1):
            heights[r][c] = rng.randint(0, 1_000_000)
    for i, (r, c, wall_r, wall_c) in enumerate(path):
        heights[r][c] = 0
        if top < wall_r < bottom and 1 < wall_c < last:
            heights[wall_r][wall_c] = HIGH - 500_000 * i - rng.randrange(500_000)
