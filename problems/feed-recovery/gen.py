def gen(stage, rng):
    symbols = ["ABC", "XYZ", "QRS"]
    lost, late, twice = rng.choice((0, 0.1, 0.2)), rng.choice((0, 0.2, 0.4)), rng.choice((0, 0.15, 0.3))
    snapshots = rng.choice((0, 0.12, 0.25))
    state, arrivals = {}, []  # (when it arrives, tie-break, call)

    def arrive(when, call):
        arrivals.append((when, len(arrivals), call))

    for number in range(1, rng.randint(3, 25)):
        symbol, change = rng.choice(symbols), rng.choice((-3, -2, -1, 1, 2, 5))
        state[symbol] = state.get(symbol, 0) + change
        call = ["onUpdate", [number, symbol, change]]
        if rng.random() >= lost:
            arrive(number + (rng.randint(1, 5) if rng.random() < late else 0), call)
        if rng.random() < twice:
            arrive(number + rng.randint(0, 5), call)
        if rng.random() < snapshots:
            arrive(number + rng.randint(0, 4), ["onSnapshot", [number, dict(state)]])
    calls = []
    for _, _, call in sorted(arrivals, key=lambda a: a[:2]):
        calls.append(call)
        r = rng.random()
        if r < 0.3:
            calls.append(["quantity", [rng.choice(symbols)]])
        elif r < 0.4:
            calls.append(["isLive", []])
        elif r < 0.45:
            calls.append(["lastApplied", []])
    return {"init": [], "calls": calls + [["quantity", [s]] for s in symbols] + [["isLive", []], ["lastApplied", []], ["gaps", []]]}


def large(stage, rng):
    return None
