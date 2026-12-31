def gen(stage, rng):
    symbols = rng.randint(1, 3)
    quotes, arrived = [], rng.randint(0, 6)
    for _ in range(rng.choice((0, 2, 4, 6, 6, 8, 8, 10))):
        made = max(0, arrived - rng.choice((0, 0, 1, 2, 3, 6)))
        quotes.append([rng.randrange(symbols), made, arrived, rng.randint(90, 110)])
        arrived += rng.choice((0, 1, 1, 2, 4))
    trades = [[rng.randrange(symbols), rng.choice([rng.randint(0, 20), *(q[2] + rng.randint(-1, 2) for q in quotes if q[2])])] for _ in range(rng.choice((0, 2, 3, 4, 5, 6)))]
    return {"args": [quotes, trades, rng.choice((0, 2, 3, 4, 5, 6, 8, 20))]}


def large(stage, rng):
    def symbol():
        return 0 if rng.random() < 0.95 else rng.randint(1, 9_999)

    quotes, arrived, price = [], 28_800_000, 10_000
    for i in range(80_000):
        arrived += rng.randint(0, 700)
        price = max(1, price + rng.randint(-2, 2))
        # In the middle of the day, a broken line sends old quotes again.
        made = rng.randint(28_800_000, 30_000_000) if 30_000 <= i < 50_000 else arrived - rng.randint(0, 20)
        quotes.append([symbol(), max(28_800_000, min(made, arrived)), arrived, price])
    trades = []
    for first, last, count in ((0, 4_000, 60_000), (45_000, 50_000, 20_000), (50_000, 79_999, 20_000)):
        trades += [[symbol(), rng.randint(quotes[first][2], quotes[last][2])] for _ in range(count)]
    rng.shuffle(trades)
    # When the line is repaired, quotes that it had held back arrive all at once.
    held_until, made = quotes[50_000][2], quotes[40_000][2]
    quotes[50_000:50_000] = [[0, made - i, held_until, 10_000] for i in range(15_000)]
    return {"args": [quotes, trades, 20_000_000]}
