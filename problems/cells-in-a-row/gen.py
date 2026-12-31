def gen(stage, rng):
    cells = rng.choice((1, 5, 10, 10, 20, 20, 20, 40, 150))
    if stage > 1 and rng.random() < 0.2:
        cells = 1_000_000_000
    most = 64 if cells > 40 else rng.choice((2, 4, max(1, cells // 2)))
    used, calls = {}, []  # the blocks as we expect them, so that most calls name a real one

    def place(size):
        for start in sorted([0, *(s + n for s, n in used.items())]):
            if start + size <= cells and all(start + size <= s or s + n <= start for s, n in used.items()):
                return start
        return -1

    for _ in range(rng.randint(3, 16 if stage == 1 else 26)):
        r, size = rng.random(), rng.randint(1, most)
        start = rng.choice(sorted(used)) if used and rng.random() < 0.85 else rng.randrange(min(cells, 40))
        if stage == 3 and r < 0.3:
            calls.append(["resize", [start, size]])
            old = used.pop(start, 0)
            if old:
                fits = start + size <= cells and all(start + size <= s or s + n <= start for s, n in used.items())
                if fits:
                    used[start] = size
                else:
                    used[start] = old
                    new = place(size)
                    if new != -1:
                        del used[start]
                        used[new] = size
        elif r < 0.65:
            calls.append(["take", [size]])
            new = place(size)
            if new != -1:
                used[new] = size
        else:
            calls.append(["giveBack", [start]])
            used.pop(start, None)
    return {"init": [cells], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    # 60,000 blocks of one cell, then every second one is given back. Anything longer goes behind them.
    small = 60000
    calls = [["take", [1]] for _ in range(small)]
    calls += [["giveBack", [start]] for start in rng.sample(range(0, small, 2), small // 2)]
    end, taken = small, []
    if stage == 2:
        calls += [["take", [1]], ["giveBack", [0]]] * 15000  # the shortest request, while 30,000 places fit
        for _ in range(12000):
            size = rng.randint(2, 64)
            calls.append(["take", [size]])
            taken.append(end)
            end += size
            if rng.random() < 0.6:
                end = taken.pop()
                calls.append(["giveBack", [end]])
        calls += [["giveBack", [start]] for start in taken]
        calls.append(["take", [64]])
        return {"init": [1_000_000_000], "calls": calls}
    for _ in range(5000):
        a, b = rng.randint(2, 40), rng.randint(2, 64)
        calls += [["take", [a]], ["take", [b]]]
        calls.append(["resize", [end, rng.randint(a + 1, 64)]])  # blocked by the second block, so it moves
        calls.append(["resize", [end + a, rng.randint(1, b)]])
        calls += [["giveBack", [end + a]], ["giveBack", [end + a + b]]]
    return {"init": [1_000_000_000], "calls": calls}
