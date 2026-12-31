def gen(stage, rng):
    if rng.random() < 0.03:  # so many offers at the same price that the order of equal ones shows
        sites = rng.choice((2, 2, 3))
        offers = [[*rng.sample(range(sites), 2), rng.randint(1, 2)] for _ in range(rng.randint(20, 30))]
        return {"args": [sites, [], offers, [0] * sites]}
    sites = rng.choice((1, 2, 3, 3, 4, 4, 5))
    unit = 250_000_000 if rng.random() < 0.1 else 1  # sometimes prices near the largest allowed
    most = rng.choice((2, 4))

    def price():
        return rng.randint(1, most) * unit

    existing = [[rng.randrange(sites), rng.randrange(sites)] for _ in range(rng.choice((0, 0, 1, 2)))]
    offers = [[rng.randrange(sites), rng.randrange(sites), price()] for _ in range(rng.randint(0, 5))]
    chance = rng.choice((0, 0.5, 1))
    ports = [price() if rng.random() < chance else 0 for _ in range(sites)]
    return {"args": [sites, existing, offers, ports]}


def large(stage, rng):
    sites, offers = 30_000, 60_000
    name = list(range(sites))
    rng.shuffle(name)
    # The first 18,000 sites are joined already: two long rows of sites, one listed in each direction, and links between them.
    existing = [[name[i + 1], name[i]] for i in range(8_999)] + [[name[i], name[i + 1]] for i in range(9_000, 17_999)]
    existing += [[name[rng.randrange(18_000)], name[rng.randrange(18_000)]] for _ in range(60_000 - len(existing))]

    def price():  # few different prices, so many offers cost the same
        return rng.randint(1, 500) * 2_000_000

    # Every other site has at least one offer that leads to the rest, so the answer is never empty.
    links = [[name[i], name[rng.randrange(i)], price()] for i in range(18_000, sites)]
    links += [[rng.randrange(sites), rng.randrange(sites), price()] for _ in range(offers - len(links))]
    rng.shuffle(links)
    ports = [price() if rng.random() < 0.5 else 0 for _ in range(sites)]
    return {"args": [sites, existing, links, ports]}
