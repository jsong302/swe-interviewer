from itertools import combinations


def fewest(length, sprinklers):
    """Tries every group of sprinklers, the smallest groups first."""
    edges = {0, length}
    for position, reach in sprinklers:
        edges |= {edge for edge in (position - reach, position + reach) if 0 < edge < length}
    edges = sorted(edges)
    pieces = list(zip(edges, edges[1:]))  # no sprinkler starts or ends inside a piece
    for size in range(1, len(sprinklers) + 1):
        for group in combinations(sprinklers, size):
            if all(any(p - r <= start and end <= p + r for p, r in group) for start, end in pieces):
                return size
    return -1
