# stage: 1
# Mixes up "nothing needs to be rented" and "it cannot be done".
class Groups:
    """Which sites can already reach each other."""

    def __init__(self, sites):
        self.count = sites
        self._parent = list(range(sites))
        self._size = [1] * sites

    def join(self, a, b):
        """Joins the groups of two sites. False if they were in the same group."""
        a, b = self._top(a), self._top(b)
        if a == b:
            return False
        if self._size[a] < self._size[b]:
            a, b = b, a
        self._parent[b] = a
        self._size[a] += self._size[b]
        self.count -= 1
        return True

    def _top(self, site):
        parent = self._parent
        while parent[site] != site:
            parent[site] = parent[parent[site]]
            site = parent[site]
        return site


def cheapest(sites, existing, for_rent):
    """[total price, numbers rented...], or None if the sites cannot all be joined."""
    groups = Groups(sites)
    for a, b in existing:
        groups.join(a, b)
    total, rented = 0, []
    for price, number, a, b in sorted(for_rent):
        if groups.join(a, b):
            total += price
            rented.append(number)
    return [total, *sorted(rented)] if groups.count == 1 and rented else None


def join_sites(sites, existing, offers, ports):
    links = [(price, number, a, b) for number, (a, b, price) in enumerate(offers)]
    carrier = sites  # the carrier counts as one more site, and a port is a link to it
    port_links = [(price, len(offers) + site, site, carrier) for site, price in enumerate(ports) if price > 0]
    plans = [
        cheapest(sites, existing, links),
        cheapest(sites + 1, existing, links + port_links),
    ]
    return min((plan for plan in plans if plan is not None), default=[])
