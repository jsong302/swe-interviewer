UNIT = 1_000_000


def gen(stage, rng):
    currencies = rng.randint(2, 4)
    offers = []
    for _ in range(rng.choice((1, 3, 5, 6, 8, 10, 12))):
        sold, bought = rng.sample(range(currencies), 2)
        rate = rng.choice((150_000, 333_333, 500_000, 750_000, 900_000, 1_000_000, 1_100_000, 1_250_000, 2_000_000, 3_000_000))
        offers.append([sold, bought, rate, rng.choice((1, 1, 1, 5, 10, 20, 40))])
    start = rng.randrange(currencies)
    target = start if rng.random() < 0.15 else rng.randrange(currencies)
    return {"args": [currencies, offers, start, rng.choice((3, 10, 20, 40, rng.randint(1, 60))), target, rng.randint(1, 5)]}


def large(stage, rng):
    currencies, most = 150, 1_000
    worth = [rng.uniform(0.7, 1.4) for _ in range(currencies)]
    worth[0] = 1.0

    def offer(sold, bought, gain, least):
        return [sold, bought, int(worth[sold] / worth[bought] * (1 + gain) * UNIT), least]

    # One long round trip earns a little, so there is something to gain until the last conversion.
    trip = list(range(currencies))
    rng.shuffle(trip)
    offers = [offer(a, b, rng.uniform(0.00001, 0.00003), 1) for a, b in zip(trip, trip[1:] + trip[:1])]
    while len(offers) < 4_000:
        sold, bought = rng.sample(range(currencies), 2)
        offers.append(offer(sold, bought, -rng.uniform(0.0001, 0.02), rng.choice((1, 1_000_000, 300_000_000_000, 900_000_000_000))))
    rng.shuffle(offers)
    return {"args": [currencies, offers, trip[0], 480_000_000_000, trip[most % currencies], most]}
