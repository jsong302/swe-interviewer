def shuffled(nodes, links, thresholds, updates, rng):
    """Gives the nodes random numbers, so that numbers say nothing about who feeds whom."""
    name = list(range(nodes))
    rng.shuffle(name)
    out = [0] * nodes
    for node, threshold in enumerate(thresholds):
        out[name[node]] = threshold
    links = [[name[s], name[t], w] for s, t, w in links]
    rng.shuffle(links)
    return {"args": [out, links, [[name[node], value] for node, value in updates]]}


def gen(stage, rng):
    nodes = rng.randint(2, 10)
    inputs = rng.randint(1, max(1, nodes // 3))
    links = []
    for target in range(inputs, nodes):
        for _ in range(rng.randint(1, 3)):
            links.append([rng.randrange(max(0, target - rng.choice((2, 4, 9))), target), target, rng.choice((-3, -2, -1, 1, 2, 3))])
    thresholds = [rng.choice((1, 1, 2, 3)) if node < inputs else rng.choice((1, 3, 8, 20, 40)) for node in range(nodes)]
    if rng.random() < 0.5:  # a short and a long way to the same node, with changes that partly cancel out
        links += [[0, nodes, 1], [nodes, nodes + 1, 1], [0, nodes + 2, 3], [nodes + 1, nodes + 2, rng.choice((-3, -2, -1))]]
        thresholds += [1, 1, rng.choice((8, 15, 25))]
        nodes += 3
    updates = [[rng.randrange(inputs), rng.randint(-10, 10)] for _ in range(rng.choice((0, 1, 4, 10, 15)))]
    return shuffled(nodes, links, thresholds, updates, rng)


def large(stage, rng):
    inputs, baskets, steps = 30_000, 5_000, 30
    links, thresholds = [], [rng.randint(1, 50) for _ in range(inputs)]
    whole = inputs + baskets
    for i in range(inputs):  # one node reads every input, and each input is also in a basket
        links.append([i, whole, rng.randint(1, 5)])
        links.append([i, inputs + i % baskets, rng.choice((-2, -1, 1, 2))])
    thresholds += [rng.randint(1, 500) for _ in range(baskets)] + [100]
    links += [[inputs + i, whole, 1] for i in range(baskets)]
    first = whole + 1  # a node that splits in two and joins again, many times over
    thresholds.append(1)
    links.append([0, first, 1])
    for _ in range(steps):
        links += [[first, first + 1, 1], [first, first + 2, 1], [first + 1, first + 3, 2], [first + 2, first + 3, -1]]
        thresholds += [1, 1, 1]
        first += 3
    updates = [[0 if rng.random() < 0.04 else rng.randrange(inputs), rng.randint(1, 1_000_000)] for _ in range(50_000)]
    return shuffled(len(thresholds), links, thresholds, updates, rng)
