STEPS = (0, 1, 5, 9, 10, 11, 20, 40, 49, 50, 51, 80)
STABLE = 50


def gen(stage, rng):
    base, cap, crashes = rng.choice((5, 10, 20)), rng.choice((1, 3, 4, 10)), rng.choice((2, 3, 3, 4))
    cap *= base
    names, needs, calls, now = [], {}, [], 0

    def call(method, *args):
        calls.append([method, list(args)])

    def add():
        name = "ABCDEFGH"[len(names)]
        needs[name] = rng.sample(names, min(len(names), rng.choice((0, 1, 1, 1, 2))))
        call("add", name, needs[name])
        names.append(name)

    def bring_up(rounds):
        for _ in range(rounds):
            call("tick", now)
            for n in names:
                call("ready", n, now)

    for _ in range(rng.randint(2, 6)):
        add()
    if rng.random() < 0.1:
        call("add", rng.choice(names), [])
        call("add", "Y", [names[0], "Z"])
    # A few names get most of the trouble, so that rows of crashes and long runs both happen.
    weak = rng.sample(names, 2)
    actions = ["tick", "ready", "exit", "all up", "dies again", "wait", "loses a need", "reset", "state", "add"]
    weights = [5, 4, 6, 3, 2, 2, 2.5, 1, 1, 0.3]
    if stage >= 2:
        actions += ["hold", "release", "short hold"]
        weights += [2, 2, 1.5]
    for _ in range(rng.randint(3, 25)):
        name = rng.choice(weak if rng.random() < 0.7 else names)
        if rng.random() < 0.02:
            name = "Z"
        action = rng.choices(actions, weights)[0]
        if action == "tick":
            now += rng.choice(STEPS)
            call("tick", now)
        elif action == "ready":
            now += rng.choice((0, 0, 1, 5))
            call("ready", name, now)
        elif action == "exit":
            now += rng.choice(STEPS)
            call("exited", name, now)
        elif action == "all up":
            now += rng.choice((0, cap))
            bring_up(rng.randint(1, len(names)))
        elif action == "dies again":
            for _ in range(rng.randint(1, crashes)):
                now += rng.choice((base, 2 * base, cap, cap))
                call("tick", now)
                call("exited", name, now)
        elif action == "wait":
            now += rng.choice((STABLE - 1, STABLE, STABLE + 1))
        elif action == "loses a need" and needs.get(name):
            need = rng.choice(needs[name])
            if rng.random() < 0.6:
                call("exited", name, now)
                now += cap
                bring_up(2)
            now += rng.choice((1, STABLE, STABLE))
            call("exited", need, now)
            now += cap
            call("tick", now)
            call("ready", need, now)
            call("tick", now)
            call("exited", name, now)
        elif action == "reset":
            call("reset", name)
        elif action == "state":
            call("state", name)
        elif action == "add" and len(names) < 8:
            add()
        elif action == "hold":
            call("hold", name, now)
        elif action == "release":
            call("release", name)
        elif action == "short hold":
            if rng.random() < 0.5:
                call("exited", name, now)
            call("hold", name, now)
            now += rng.choice((0, 1, base))
            call("release", name)
            call("tick", now)
    for n in names:
        call("state", n)
    call("tick", now + 1000)
    call("journal", rng.choice((0, 0, 3)))
    return {"init": [rng.randint(1, 3), base, cap, STABLE, crashes], "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    slots, hubs, leaves = 4, 100, 29_900
    names = [f"hub{i}" for i in range(hubs)] + [f"s{i}" for i in range(leaves)]
    calls = [["add", [f"hub{i}", []]] for i in range(hubs)]
    calls += [["add", [f"s{i}", [f"hub{i % hubs}"]]] for i in range(leaves)]
    now = 0

    def bring_up(group):
        nonlocal now
        for i in range(0, len(group), slots):
            now += 1
            calls.append(["tick", [now]])
            calls.extend(["ready", [n, now]] for n in group[i : i + slots])

    bring_up(names)
    for i in range(4000):
        if i % 1000 == 500:
            hub = rng.randrange(hubs)
            calls.append(["exited", [f"hub{hub}", now]])
            now += 100
            bring_up([f"hub{hub}"])
            bring_up([f"s{j}" for j in range(hub, leaves, hubs)])
        group = rng.sample(range(leaves), slots)
        calls.extend(["exited", [f"s{j}", now]] for j in group)
        calls.extend(["tick", [now + k]] for k in range(1, 6))
        now += 100
        bring_up([f"s{j}" for j in sorted(group)])
    calls.append(["journal", [30_000]])
    return {"init": [slots, 100, 100, 1_000_000, 1_000_000], "calls": calls}
