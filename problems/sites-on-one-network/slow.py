# stage: 1
# Gives every site a group number, and rewrites the numbers of a whole group at each join.
def join_sites(sites, existing, offers, ports):
    links = [(price, i, a, b) for i, (a, b, price) in enumerate(offers)]
    port_links = [(price, len(offers) + s, s, sites) for s, price in enumerate(ports) if price]

    def cheapest(count, for_rent):
        group = list(range(count))
        left, total, rented = count, 0, []
        for price, number, a, b in [(0, -1, a, b) for a, b in existing] + sorted(for_rent):
            old, new = group[a], group[b]
            if old == new:
                continue
            group = [new if g == old else g for g in group]
            left -= 1
            total += price
            if number >= 0:
                rented.append(number)
        return [total, *sorted(rented)] if left == 1 else None

    return min(filter(None, (cheapest(sites, links), cheapest(sites + 1, links + port_links))), default=[])
