FIELDS = ("lot", "margin", "symbol")
SYMBOLS = ("AB", "CD", "EF")


def gen(stage, rng):
    items, parents, calls, sent = [], {}, [], []
    horizon = rng.choice((6, 12, 30))

    def call(method, *args):
        calls.append([method, list(args)])

    def moment():
        return rng.randint(0, horizon)

    def add():
        id = "PQabcdef"[len(items)]
        parent = None
        if items and rng.random() < 0.85:
            parent = items[min(1, len(items) - 1)] if rng.random() < 0.6 else rng.choice(items)
        call("add", id, parent, rng.choice((0, 0, 0, moment())))
        items.append(id)
        parents[id] = parent

    def message(item, field):
        if sent and rng.random() < 0.35:  # another word on something the vendor sent before
            item, field, time, revision = rng.choice(sent)
            revision += rng.choice((-1, -1, 0, 1, 1, 2))
        else:
            time, revision = moment(), rng.randint(1, 4)
        if rng.random() < 0.3:
            call("withdraw", item, field, time, revision)
        else:
            values = SYMBOLS if field == "symbol" else ("1", "10", "100")
            call("load", item, field, time, None if rng.random() < 0.2 else rng.choice(values), revision)
        sent.append((item, field, time, revision))

    for _ in range(rng.randint(2, 6)):
        add()
    if rng.random() < 0.1:
        call("add", items[0], None, 0)
        call("add", "y", "nobody", 0)
        call("end", "nobody", 5)
        call("load", "nobody", "lot", 0, "1", 1)
    busy = rng.choice(FIELDS)
    favourite = [(rng.choice(items), moment()) for _ in range(2)]  # asked again and again, as systems do
    for _ in range(rng.randint(5, 40)):
        r = rng.random()
        item = rng.choice(items)
        field = busy if rng.random() < 0.6 else rng.choice(FIELDS)
        if r < 0.45:
            message(item, field)
        elif r < 0.72:
            time = moment()
            if rng.random() < 0.6:
                item, time = rng.choice(favourite)
            call("value", item, field, time)
        elif r < 0.76:  # ask, change something further up, ask again
            time, source = moment(), item
            for _ in range(rng.randint(1, 3)):
                source = parents[source] or source
            call("value", item, field, time)
            start, revision = rng.randint(0, time), rng.randint(2, 6)
            call("load", source, field, start, rng.choice(SYMBOLS if field == "symbol" else ("1", "10", "100", "1000")), revision)
            sent.append((source, field, start, revision))
            call("value", item, field, time)
        elif r < 0.82:
            call("find", rng.choice(SYMBOLS), moment())
        elif r < 0.85:
            call("facts", item, moment())
        elif r < 0.90:
            call("end", item, rng.choice((None, moment(), moment())))
        elif r < 0.92 and len(items) < 8:
            add()
        elif stage >= 2:
            if rng.random() < 0.2:
                call("version")
            else:
                call("valueAtVersion", item, field, moment(), rng.randint(0, len(calls)))
    for item in items:
        call("value", item, busy, moment())
        call("facts", item, moment())
    for symbol in SYMBOLS:
        call("find", symbol, moment())
    if stage >= 2:
        call("version")
        call("end", rng.choice(items), moment())
        for _ in range(8):
            call("valueAtVersion", rng.choice(items), busy, moment(), rng.randint(0, len(calls)))
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    hour, hours, instruments = 60, 30_000, 20_000
    calls = [["add", ["exchange", None, 0]], ["add", ["product", "exchange", 0]]]
    calls += [["add", [f"i{n}", "product", 0]] for n in range(instruments)]
    calls += [["load", [f"i{n}", "symbol", 0, f"S{n}", 1]] for n in range(instruments)]
    late = set(rng.sample(range(hours), 5_000))
    calls += [["load", ["product", "margin", h * hour, str(h % 97), 1]] for h in range(hours) if h not in late]
    waiting = sorted(late)
    rng.shuffle(waiting)
    for k in range(20_000):
        if waiting and k % 4 == 0:
            h = waiting.pop()
            calls.append(["load", ["product", "margin", h * hour, str(h % 89), 1]])
        n = rng.randrange(instruments)
        time = rng.randrange(hours * hour)
        if k % 20 == 0:  # the symbol moves on to another instrument
            calls.append(["load", [f"i{n}", "symbol", time, f"S{rng.randrange(instruments)}", 1]])
        calls.append(["value", [f"i{n}", "margin", time]])
        calls.append(["value", [f"i{rng.randrange(instruments)}", "margin", rng.randrange(hours * hour)]])
        calls.append(["find", [f"S{n}", time]])
    return {"init": [], "calls": calls}
