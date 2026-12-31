from itertools import combinations


def join_sites(sites, existing, offers, ports):
    """Tries every set of offers and ports. A cheapest one never needs more of them than there are sites."""
    items = list(range(len(offers))) + [len(offers) + s for s in range(sites) if ports[s]]
    found = []
    for count in range(min(len(items), sites) + 1):
        for rented in combinations(items, count):
            links = [tuple(link) for link in existing] + [tuple(offers[i][:2]) for i in rented if i < len(offers)]
            on_carrier = [i - len(offers) for i in rented if i >= len(offers)]
            links += [(on_carrier[0], s) for s in on_carrier]
            reached = {0}
            for _ in range(sites):
                reached |= {b for a, b in links if a in reached} | {a for a, b in links if b in reached}
            if len(reached) == sites:
                price = sum(offers[i][2] if i < len(offers) else ports[i - len(offers)] for i in rented)
                found.append([price, *rented])
    return min(found, default=[])
