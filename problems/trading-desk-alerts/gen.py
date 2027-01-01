def gen(stage, rng):
    calls, names, alerts = [], [], 0
    symbols = ["A", "B", "C"][: rng.randint(1, 3)]
    price = {symbol: 100 for symbol in symbols}
    waiting = dict.fromkeys(symbols, 0)  # open shares

    def call(method, *args):
        calls.append([method, list(args)])

    def a_level():
        kind = rng.choice(("price", "price", "position", "open"))
        limit = rng.randint(96, 104) if kind == "price" else 100 * rng.randint(*((0, 5) if kind == "open" else (-4, 4)))
        return f"{kind} {rng.choice(symbols)} {rng.choice(('above', 'below'))} {limit}"

    def a_text(before):
        """One that may use the first `before` conditions"""
        if before == 0 or rng.random() < 0.3:
            return a_level()
        kind = rng.choice(("all", "any", "all", "any", "not"))
        parts = [rng.choice(names[max(0, before - 6) : before]) for _ in range(1 if kind == "not" else rng.choice((1, 2, 2, 3, 4, 5, 7)))]
        return " ".join([kind, *parts])

    def condition(text):
        names.append(f"c{len(names) + 1}")
        call("addCondition", names[-1], text)

    def alert():
        nonlocal alerts
        alerts += 1
        call("addAlert", f"a{alerts}", rng.choice(names[-6:]), rng.choice(names))

    def event():
        symbol, r = rng.choice(symbols), rng.random()
        if r < 0.50:
            price[symbol] = min(106, max(94, price[symbol] + rng.choice((-4, -2, -1, -1, 0, 1, 1, 2, 4))))
            call("price", symbol, price[symbol])
        elif r < 0.57:
            call("noPrice", symbol)
        elif r < 0.74:
            shares = 100 * rng.randint(1, 4)
            waiting[symbol] += shares
            call("order", symbol, shares)
        elif waiting[symbol]:
            shares = rng.choice((waiting[symbol], min(waiting[symbol], 100), rng.randint(1, waiting[symbol])))
            waiting[symbol] -= shares
            if r < 0.80:
                call("cancel", symbol, shares)
            else:
                call("fill", symbol, rng.choice(("buy", "buy", "sell")), shares)

    for symbol in symbols:
        if rng.random() < 0.7:
            call("price", symbol, 100)
    for _ in range(rng.randint(2, 4)):
        condition(a_level())
    for _ in range(rng.randint(2, 8)):
        condition(a_text(len(names)))
    if rng.random() < 0.7:  # the position and the open shares of one symbol together
        symbol = rng.choice(symbols)
        condition(f"position {symbol} {rng.choice(('above', 'below'))} {100 * rng.randint(-3, 3)}")
        condition(f"open {symbol} {rng.choice(('above', 'below'))} {100 * rng.randint(1, 4)}")
        condition(f"{rng.choice(('all', 'any'))} {names[-1]} {names[-2]}")
        condition(f"not {names[-1]}")
        alerts += 1
        call("addAlert", f"a{alerts}", *rng.sample(names[-2:], 2))
        for _ in range(rng.randint(1, 3)):
            waiting[symbol] += 400
            call("order", symbol, 400)
            shares = rng.choice((100, 200, 300, 400))
            waiting[symbol] -= shares
            call("fill", symbol, rng.choice(("buy", "sell")), shares)
    for _ in range(rng.randint(2, 6)):
        alert()
    if rng.random() < 0.08:
        call("addCondition", "c1", "open A above 7")
        call("addCondition", "late", "any c1 later")
        call("addCondition", "late", "not later")
        call("addAlert", "a1", "c1", "c1")
        call("addAlert", "b1", "c1", "c0")
        call("addAlert", "b1", "c0", "c1")
        call("value", "late")
        call("isArmed", "b1")
        call("addCondition", "late", "not c1")
        call("addAlert", "b1", "c1", "late")
        call("value", "late")
        call("isArmed", "b1")
    for _ in range(rng.randint(15, 55)):
        r = rng.random()
        if stage >= 2 and r < 0.14:
            place = rng.randrange(len(names))
            text = a_text(place)
            if rng.random() < 0.2:  # may name itself, or one that came later
                later = rng.choice(names[max(0, place - 1) :])
                text = rng.choice((f"all {later} {rng.choice(names)}", f"any {rng.choice(names)} {later}", f"not {later}"))
            call("change", names[place] if rng.random() < 0.97 else "c0", text)
        elif r < 0.17:
            condition(a_text(len(names)))
        elif r < 0.20:
            alert()
        elif r < 0.24:
            call("value", rng.choice(names))
        elif r < 0.28:
            call("isArmed", f"a{rng.randint(1, alerts)}")
        elif r < 0.30:
            call("fired", rng.randint(0, 3))
        else:
            event()
    for name in names:
        call("value", name)
    for n in range(alerts):
        call("isArmed", f"a{n + 1}")
    call("fired", 0)
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    calls = []

    def call(method, *args):
        calls.append([method, list(args)])

    # A band is true while the price is between two limits. Every second stretch of 7 cents is a band.
    bands = {"B": 11_000, "W": 500}
    watched = ["big", "late", "both", "much", "idle"]
    alerts, texts = 0, {}

    def condition(name, text, watch=True):
        call("addCondition", name, text)
        if watch:
            watched.append(name)

    def alert(when, again):
        nonlocal alerts
        alerts += 1
        call("addAlert", f"a{alerts}", when, again)

    for s, count in bands.items():
        for n in range(count):
            low = 10_000 + 14 * n
            condition(f"{s}l{n}", f"price {s} above {low}", False)
            condition(f"{s}h{n}", f"price {s} below {low + rng.randint(6, 8)}", False)
            condition(f"{s}b{n}", f"all {s}l{n} {s}h{n}", False)
        for n in range(12 if s == "B" else 3):
            # The prices of the day stay near the middle, and those bands are named last. Some are named twice.
            parts = sorted(range(count), key=lambda band: rng.random() * 400 - abs(band - count // 2))
            parts = (rng.sample(parts, 200) if n % 2 else []) + parts
            texts[f"{s}any{n}"] = " ".join(["any", *(f"{s}b{band}" for band in parts)])
            condition(f"{s}any{n}", texts[f"{s}any{n}"])
        for n in range(3):
            condition(f"{s}none{n}", f"not {s}any{n}")
        for n in range(0, count, 7):
            alert(f"{s}b{n}", f"{s}b{(n + 3) % count}")
    for n in range(bands["W"]):
        condition(f"Wn{n}", f"not Wb{n}", False)
    for n in range(2):
        parts = [f"Wn{m}" for m in range(bands["W"])]
        parts += rng.sample(parts, 150 * n)
        rng.shuffle(parts)
        condition(f"Wall{n}", " ".join(["all", *parts]))
        alert(f"Wall{n}", f"Wany{n}")
    condition("k0", "not Wall1")
    for n in range(1, 90):
        condition(f"k{n}", f"not k{n - 1}", n % 20 == 9)
    condition("big", "position B above 100", False)
    condition("late", "open B above 100", False)
    condition("small", "position B below 100", False)
    condition("none", "open B below 100", False)
    condition("both", "all big late", False)
    condition("idle", "all small none", False)
    condition("busy", "not idle", False)
    condition("much", "all big Bany0", False)
    condition("calm", "not both", False)
    for when, again in (("both", "calm"), ("calm", "both"), ("idle", "busy"), ("much", "Bnone0"), ("Bany1", "Bnone1"), ("k89", "k88")):
        alert(when, again)
    cell = {s: count for s, count in bands.items()}  # which stretch of 7 cents the price is in
    way, shares, lent = 1, 0, 0
    for n in range(85_000):
        s = "W" if n % 10 == 0 else "B"
        if rng.random() < 0.001 or not 50 < cell[s] < 2 * bands[s] - 50:
            way = 1 if cell[s] < bands[s] else -1
        cell[s] += way if rng.random() < 0.8 else -way
        call("price", s, 10_000 + 7 * cell[s] + rng.randint(1, 6))
        if n in (30_000, 60_000):
            call("noPrice", s)
            call("value", "Wany1")
            call("value", "Wall1")
        if n == 20_005:  # large groups that begin when the prices are known
            condition("new", texts["Wany0"])
            alert("new", "Wnone0")
            call("isArmed", f"a{alerts}")
        if n == 40_005:
            call("change", "new", " ".join(["all", *(f"Wn{m}" for m in range(bands["W"]))]))
        if n == 50_005:
            call("change", "Bany11", texts["Bany10"])
        if n % 10 == 5 and n // 200 in (100, 200, 250):
            call("value", "new")
            call("value", "Bany11")
        if n % 100 == 1:
            shares = rng.choice((100, 200, 300))
            call("order", "B", shares + 200)
            call("value", rng.choice(watched))
        if n % 100 == 51:
            call("cancel", "B", shares)
            call("fill", "B", "buy" if n % 200 == 51 else "sell", 200)
            call("value", rng.choice(watched[:5]))
        if n % 100 in (3, 30, 73):
            at = max(0, cell[s] // 2 + rng.randint(-4, 4))
            call("change", f"{s}l{at}", f"price {s} above {10_000 + 14 * at + rng.randint(-9, 3)}")
        if n % 1000 in (500, 523):  # near the price, and not always allowed
            at = cell[s] // 2 + rng.randint(-3, 3)
            form = rng.choice((f"any {s}h{at} {s}l{at}", f"not {s}l{at}", f"all {s}l{at} {s}l{at} {s}h{at}", f"all {s}l{at} {s}any0"))
            call("change", f"{s}b{at}", form)
            lent = at
        if n % 1000 in (520, 533):  # back to what it was
            call("change", f"{s}b{lent}", f"all {s}l{lent} {s}h{lent}")
        if n % 100 == 5:
            call("isArmed", f"a{rng.randint(1, alerts)}")
        if n % 100 == 7:
            call("value", rng.choice(watched))
            call("value", f"Bb{cell[s] // 2}")
        if n % 10_000 == 9999:
            call("fired", rng.randint(0, 2000))
    call("fired", 0)
    return {"init": [], "calls": calls}
