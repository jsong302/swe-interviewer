SIDES = ("buy", "sell")


def gen(stage, rng):
    calls, venues, orders = [], [], []
    children = 0  # how many children there may be, a guess from what was asked for
    reported = []
    unit = rng.choice((1, 5, 10))
    main_side = rng.choice(SIDES)

    def call(method, *args):
        calls.append([method, list(args)])

    def a_side():
        return main_side if rng.random() < 0.85 else rng.choice(SIDES)

    def quote():
        call("quote", rng.choice(venues), a_side(), 100 + rng.choice((-1, 0, 0, 0, 1)), unit * rng.choice((0, 2, 5, 8, 10, 13, 20)))

    def tier():
        call("addTier", rng.choice(venues), unit * rng.choice((1, 2, 2, 5, 5, 10, 12)), rng.choice((-120, -30, 0, 10, 50, 110)))

    def submit():
        nonlocal children
        orders.append(f"o{len(orders) + 1}")
        side = a_side()
        limit = 100 + rng.choice((-1, 0, 1, 1)) * (1 if side == "buy" else -1)
        call("submit", orders[-1], side, unit * rng.choice((3, 5, 10, 20, 27)) + rng.choice((0, 0, 1)), limit)
        children += 2

    def fill():
        if reported and rng.random() < 0.22:
            child, name, quantity = rng.choice(reported)
        else:
            child = rng.randint(max(1, children - 6), children + 1)
            name, quantity = f"f{rng.randint(1, 9)}", unit * rng.choice((1, 1, 2, 3, 5))
            reported.append((child, name, quantity))
        call("fill", child, name, quantity)

    for name in "NSEW"[: rng.randint(2, 4)]:
        venues.append(name)
        call("addVenue", name, rng.choice((-30, -20, 0, 20, 30, 30, 100)), unit * rng.choice((1, 1, 2, 5)))
    if rng.random() < 0.05:
        call("addVenue", "N", 5, 5)
        call("quote", "nowhere", "buy", 100, 10)
        call("route", "nothing")
        call("status", "nothing")
    for name in venues:
        call("quote", name, main_side, 100 + rng.choice((-1, 0, 0, 1)), unit * rng.choice((5, 10, 13, 20)))
    if stage >= 2:
        for _ in range(rng.randint(2, 5)):
            tier()
    submit()
    for _ in range(rng.randint(10, 55)):
        r = rng.random()
        if r < 0.18:
            quote()
        elif r < 0.30:
            submit()
        elif r < 0.42:
            call("route", rng.choice(orders))
            children += 1
        elif r < 0.72:
            fill()
        elif r < 0.88:
            call("done", rng.randint(max(1, children - 6), children + 1), unit * rng.choice((0, 0, 1, 2, 3, 5)))
            if rng.random() < 0.5:
                call("route", rng.choice(orders))
        elif r < 0.90 and stage >= 2:
            tier()
        else:
            call("status", rng.choice(orders))
        if len(calls) % 7 == 0:  # keep the guess honest: many calls send nothing
            children = max(1, children - 1)
    for order in orders:
        call("route", order)
        call("status", order)
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    venues = [f"V{n}" for n in range(4)]
    calls = [["addVenue", [v, 10 * n, 100]] for n, v in enumerate(venues)]
    rounds, children = 28_000, 0
    calls.append(["submit", ["big", "buy", 100 * rounds, 10**6]])
    for n in range(1, rounds + 1):
        venue = rng.choice(venues)
        order = "big"
        if n % 10 == 0:
            order = f"o{n}"
            calls.append(["submit", [order, "buy", 100, 10**6]])
        price = 10_000 + n
        calls.append(["quote", [venue, "buy", price, 100]])
        calls.append(["route", [order]])
        children += 1
        calls += [["fill", [children, f"f{n}{part}", 20]] for part in "ab"]
        if n % 3 == 0:  # the others stay open
            calls.append(["done", [children, 40]])
        calls.append(["status", [order]])
        calls.append(["route", ["big"]])
        calls += [["status", ["big"]]] * 3
        if n % 1000 == 0:
            calls.append(["addTier", [venue, n, rng.randint(-20, 20)]])
    return {"init": [], "calls": calls}
