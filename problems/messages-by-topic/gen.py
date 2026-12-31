def gen(stage, rng):
    names = rng.choice((["a", "b"], ["a", "b", "ab", "c1"]))
    deepest = rng.choice((2, 3, 3, 4))

    def topic():
        return ".".join(rng.choice(names) for _ in range(rng.randint(1, deepest)))

    def pattern():
        levels = [("*" if rng.random() < 0.3 else level) for level in topic().split(".")]
        if rng.random() < 0.3:
            levels[-1] = ">"
        return ".".join(levels)

    programs, calls, taken = rng.choice((["ann", "bob", "cat", "dan"], ["1", "p", "p1", "pa"])), [], []
    for k in range(rng.randint(3, 22)):
        r = rng.random()
        if r < 0.40:
            pair = [rng.choice(programs), pattern()]
            taken.append(pair)
            calls.append(["subscribeWithLast" if stage == 3 and r < 0.30 else "subscribe", pair])
        elif r < 0.55:
            pair = rng.choice(taken) if taken and rng.random() < 0.8 else [rng.choice(programs), pattern()]
            calls.append(["unsubscribe", pair])
        else:
            calls.append(["publish", [topic(), f"m{k}" if rng.random() < 0.85 else ""]])
    calls.append(["subscribeWithLast", ["eve", pattern()]] if stage == 3 else ["publish", [topic(), "end"]])
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    calls, kept = [], []
    markets, symbols = [f"m{k}" for k in range(40)], [f"s{k}" for k in range(700)]

    def topic():
        return ["prices", rng.choice(markets), rng.choice(symbols), rng.choice(("bid", "ask", "last"))]

    if stage == 3:
        for market in markets:
            for symbol in symbols:
                calls.append(["publish", [f"prices.{market}.{symbol}.last", "1"]])
    if stage == 2:  # one pattern that everybody wants for a short time
        crowd = [f"c{k}" for k in range(22_000)]
        calls += [["subscribe", [program, "news.*"]] for program in crowd]
        rng.shuffle(crowd)
        calls += [["unsubscribe", [program, "news.*"]] for program in crowd[1:]]
        calls += [["publish", ["news.all", "x"]] for _ in range(18_000)]
    for k in range(12_000 if stage == 2 else 8_000):
        levels = topic()
        if k % 5 == 0:
            levels[3:] = [">"]
        elif k % 5 < 3:
            levels[1] = "*"
        elif k % 5 == 3:
            levels[3] = "*"
        kept.append([f"p{k % 3_000}", ".".join(levels)])
        calls.append(["subscribe", kept[-1]])
        if k % 4 == 3:
            calls.append(["unsubscribe", kept.pop(rng.randrange(len(kept)))])
    for k in range(10_000 if stage == 2 else 5_000):
        calls.append(["publish", [".".join(topic()), str(k)]])
    for k in range(9_000 if stage == 3 else 0):
        start = f"prices.{rng.choice(markets)}.{rng.choice(symbols)}"
        calls.append(["subscribeWithLast", [f"n{k}", f"{start}.{rng.choice('*>')}"]])
    return {"init": [], "calls": calls}
