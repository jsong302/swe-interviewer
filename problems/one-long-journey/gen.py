NAMES = ["bern", "bonn", "cork", "graz", "gra", "lille", "lyon", "york"]


def walk(places, rides, rng):
    route = [rng.choice(places)]
    while len(route) <= rides:
        route.append(rng.choice([place for place in places if place != route[-1]]))
    return route


def tickets_of(route):
    return [[start, end] for start, end in zip(route, route[1:])]


def gen(stage, rng):
    places = rng.sample(NAMES, rng.choice((2, 3, 4, 4, 5)))
    route = walk(places, rng.choice((1, 3, 4, 5, 6, 6, 7)), rng)
    if rng.random() < 0.3:  # ends where it began
        route[-1] = route[0]
        if len(route) > 2 and route[-2] == route[0]:
            route.pop(-2)
    tickets = tickets_of(route) if len(route) > 1 and route[-1] != route[-2] else [["bonn", "bern"]]
    kind = rng.random()
    if kind < 0.1:  # one ticket the wrong way round
        rng.choice(tickets).reverse()
    elif kind < 0.2 and len(tickets) < 6:  # a round trip that may be out of reach
        others = [name for name in NAMES if name not in places]
        tickets += tickets_of([others[0], others[1], rng.choice((others[0], places[0]))])
    rng.shuffle(tickets)
    return {"args": [tickets]}


def large(stage, rng):
    """Round trips from one big station, and one way out of it that never comes back."""
    trips, wandering, way_out = 15_500, 1_500, 17_500
    letters = "abcdefghijklmnopqrstuvwxyz"
    names = set()
    while len(names) < 1 + trips + way_out:
        names.add("".join(rng.choice(letters) for _ in range(rng.randint(4, 10))))
    first, *names = sorted(names)  # the way out starts with the earliest name of all
    rng.shuffle(names)
    hub, around, beyond = names[0], names[1 : trips + 1], names[trips + 1 :]

    route = [hub]
    for place in around:
        route += [place, hub]
    route += walk(around, wandering - 2, rng) + [hub]
    tickets = tickets_of(route + [first] + beyond)
    rng.shuffle(tickets)
    return {"args": [tickets]}
