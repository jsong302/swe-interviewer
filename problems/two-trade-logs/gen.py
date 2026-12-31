def clock(ms):
    return f"{ms // 3_600_000:02}:{ms // 60_000 % 60:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


def written(price, rng):
    """One of the ways to write a price given in ten-thousandths."""
    text = f"{price // 10_000}.{price % 10_000:04}"
    short = text.rstrip("0").rstrip(".")
    return rng.choice((text, short, short if "." not in short or len(short.split(".")[1]) == 4 else short + "0"))


def logs(times, symbols, prices, sizes, jitter, keep, rng):
    """Our trades at the given times, and a broker log that drops, adds and shifts some."""
    ours, theirs = [], []
    for n, time in enumerate(times, 1):
        symbol, buy = rng.choice(symbols), rng.random() < 0.7
        size, price = rng.choice(sizes), rng.choice(prices)
        r = rng.random()
        if r < keep:
            ours.append(f"TRADE T{n} {clock(time)} {'BUY' if buy else 'SELL'} {size} {symbol} {written(price, rng)}")
        if r > 1 - keep:
            shifted = min(86_399_999, max(0, time + rng.randint(-jitter, jitter)))
            theirs.append(f"{shifted},{symbol},{'B' if buy else 'S'},{size},{written(price, rng)}")
    rng.shuffle(ours) if rng.random() < 0.5 else None
    rng.shuffle(theirs)
    return ours, [f"B{n},{line}" for n, line in enumerate(theirs, 1)]


def gen(stage, rng):
    start = rng.choice((0, 3_599_990, 36_903_250, 86_399_960))
    times = [start + rng.randint(0, 39) for _ in range(rng.choice((0, 1, 4, 8, 12)))]
    prices = rng.choice(((1_015_000, 1_010_500, 1_010_005), (1_015_000,), (20_000, 200_000)))
    ours, broker = logs(times, ("ACME", "ZINC")[: rng.randint(1, 2)], prices, (100, 300)[: rng.randint(1, 2)], 12, 0.85, rng)
    for line in list(ours):
        if rng.random() < 0.12:
            ours.insert(rng.randint(ours.index(line) + 1, len(ours)), "CANCEL " + line.split()[1])
    return {"args": [ours, broker, rng.choice((0, 3, 8, 12, 20))]}


def large(stage, rng):
    times = [rng.randrange(28_800_000, 61_200_000) for _ in range(80_000)]
    ours, broker = logs(times, ("ACME",), (1_015_000, 1_015_000, 1_015_000, 1_015_100), (100,), 400, 0.88, rng)
    for line in ours[:1_000]:
        ours.append("CANCEL " + line.split()[1])
    return {"args": [ours, broker, 500]}
