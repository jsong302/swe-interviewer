def settle(thresholds, links, updates):
    n = len(thresholds)
    into = [[(s, w) for s, t, w in links if t == node] for node in range(n)]
    inputs, published = [0] * n, [0] * n
    for source, new_value in updates:
        inputs[source] = new_value
        decided = {}
        for node in range(n):
            decide(node, into, inputs, thresholds, published, decided)
        published = [decided[node] for node in range(n)]
    return published


def decide(node, into, inputs, thresholds, published, decided):
    """Asks every source first, however far back that goes."""
    if node not in decided:
        value = inputs[node]
        if into[node]:
            value = sum(w * decide(s, into, inputs, thresholds, published, decided) for s, w in into[node])
        moved = abs(value - published[node]) >= thresholds[node]
        decided[node] = value if moved else published[node]
    return decided[node]
