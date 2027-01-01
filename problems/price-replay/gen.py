def gen(stage, rng):
    delay = rng.choice((0, 1, 3, 5, 10))
    symbols = rng.choice((["A"], ["A"], ["A", "B"]))
    price = {s: rng.choice((3, 20, 21, 40, 60)) for s in symbols}
    moments = {s: [] for s in symbols}  # when something arrives
    began = rng.choice((0, 0, 1_700_000_000_000))
    free = dict.fromkeys(symbols, began)  # when the last bar of the symbol ended
    shares = dict.fromkeys(symbols, 1)  # how many one share has become
    calls, now, sent, where = [], began, 0, {}

    def call(method, *args):
        calls.append([method, list(args)])

    def near(symbol, spread=3):
        return max(1, price[symbol] + rng.randint(-spread, spread))

    def place(symbol):
        nonlocal sent
        sent += 1
        where[sent] = symbol
        limit = 0 if rng.random() < 0.2 else near(symbol)
        call("place", symbol, rng.choice(("buy", "buy", "sell")), rng.randint(1, 12), limit, now)
        moments[symbol].append(now + delay)

    def bar(symbol):
        nonlocal now
        wanted = [m + d for m in moments[symbol][-4:] for d in (-1, 0, 0, 1)] + [free[symbol], now]
        start = rng.choice([t for t in wanted if t >= free[symbol]])
        end = max(now, start + 1) + rng.choice((0, 1, 4))
        first, last = near(symbol), near(symbol)
        high, low = max(first, last) + rng.choice((0, 1, 2)), max(1, min(first, last) - rng.choice((0, 1, 2)))
        call("bar", symbol, start, end, first, high, low, last, rng.choice((0, 5, 9, 10, 20, 20, 30, 50, 100)))
        now, free[symbol], price[symbol] = end, end, last

    for _ in range(rng.randint(5, 24)):
        symbol = rng.choice(symbols)
        action = rng.choices(
            ("place", "crowd", "cancel", "bar", "order", "position", "result", "split", "close limits"),
            (4, 1, 1.5, 7, 1, 0.5, 2, 2 if stage >= 2 else 0, 1 if stage >= 2 else 0),
        )[0]
        if action == "place":
            now += rng.choice((0, 0, 1, 2, 5))
            place(symbol)
        elif action == "crowd":
            for _ in range(rng.randint(2, 4)):
                place(symbol)
        elif action == "cancel":
            now += rng.choice((0, 0, 1, 2))
            number = rng.randint(1, sent + 1) if rng.random() < 0.9 else 0
            call("cancel", number, now)
            if number in where:
                moments[where[number]].append(now + delay)
        elif action == "bar":
            bar(symbol)
        elif action == "order":
            call("order", rng.randint(0, sent + 1))
        elif action == "position":
            call("position", rng.choice((symbol, symbol, "Z")))
        elif action == "result":
            call("result")
        elif action == "split" and shares[symbol] <= 200:
            ratio = rng.choice((2, 2, 3, 5))
            shares[symbol] *= ratio
            call("split", symbol, ratio)
            price[symbol] = max(1, price[symbol] // ratio)
            if rng.random() < 0.5:
                call("result")
        elif action == "close limits" and shares[symbol] <= 200:  # different before a split and equal after it
            ratio, side = rng.choice((2, 3, 5)), rng.choice(("buy", "sell"))
            shares[symbol] *= ratio
            base = max(1, near(symbol, 1) // ratio) * ratio
            for extra in rng.sample(range(ratio), min(3, ratio)):
                sent += 1
                where[sent] = symbol
                call("place", symbol, side, rng.randint(2, 9), base + (extra if side == "buy" else -extra), now)
            start = now + delay  # all of them are in, but the prices are out of reach
            now = free[symbol] = start + 1
            far = 2 * base if side == "buy" else 1
            call("bar", symbol, start, now, far, far, far, far, 10)
            call("split", symbol, ratio)
            price[symbol] = base // ratio
            bar(symbol)
    for symbol in symbols:
        bar(symbol)
    for number in range(1, sent + 1):
        call("order", number)
    for symbol in symbols:
        call("position", symbol)
    call("result")
    settings = [rng.choice((0, 1000)), delay, rng.choice((7, 10, 25, 29, 50, 57, 100)), rng.choice((0, 1, 2)), rng.choice((0, 3, 5, 10))]
    return {"init": settings, "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    calls, now, sent = [], 0, 0
    others = [f"S{n}" for n in range(18_000)]

    def place(symbol, side, quantity, limit):
        nonlocal sent
        sent += 1
        calls.append(["place", [symbol, side, quantity, limit, now]])

    def bar(symbol, first, reach, last, volume):
        nonlocal now
        now += 10
        high, low = max(first, last) + reach, min(first, last) - reach
        calls.append(["bar", [symbol, now - 10, now, first, high, low, last, volume]])

    for symbol in others:
        place(symbol, "buy", rng.randint(1, 50), 0)
    for symbol in others:
        bar(symbol, rng.randint(1000, 9000), 5, rng.randint(1000, 9000), 1000)
    price = 1_000_000
    for n in range(6_000):  # most of these orders wait far away from the price
        side = rng.choice(("buy", "sell"))
        away = rng.randint(1, 400_000)
        place("MAIN", side, rng.randint(1, 30), price - away if side == "buy" else price + away)
        if n % 10 == 0:
            calls.append(["cancel", [sent - rng.randint(0, 5), now]])
        if n % 12 == 0:
            place("MAIN", side, 20, 0)
    for n in range(26_000):
        last = price + rng.randint(-300, 300)
        bar("MAIN", price, 100, last, rng.choice((0, 50, 100, 400)))
        price = last
        calls.append(["result", []])
        if n % 9 == 0:
            place("MAIN", rng.choice(("buy", "sell")), rng.randint(1, 30), price + rng.randint(-200, 200))
        if n % 10 == 0:
            bar(rng.choice(others), rng.randint(1000, 9000), 5, rng.randint(1000, 9000), 1000)
        if n % 50 == 0:
            calls.append(["cancel", [rng.randint(18_001, sent), now]])
            calls.append(["order", [rng.randint(18_001, sent)]])
        if n in (9_000, 17_000):
            calls.append(["split", ["MAIN", 2]])
            price //= 2
    return {"init": [10**9, 15, 10, 1, 100], "calls": calls}
