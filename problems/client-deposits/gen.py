CLIENTS = ("ann", "bob", "cleo", "dev", "eve")


def gen(stage, rng):
    calls, contracts, price = [], [], {}
    extra = rng.choice((0, 7, 10, 10, 25, 25, 33, 100))

    def call(method, *args):
        calls.append([method, list(args)])

    products = ["P", "Q", "R"][: rng.randint(1, 3)]
    for product in products:
        rate = rng.randint(30, 130)
        call("addProduct", product, rate, rng.choice((0, rate // 5, rate // 3, rate // 2, rate)))
        for n in range(rng.choice((1, 2, 3, 3, 4))):
            contracts.append(f"{product}{n + 1}")
            price[contracts[-1]] = rng.randint(200, 400)
            call("addContract", contracts[-1], product, price[contracts[-1]])
    clients = list(CLIENTS[: rng.randint(2, 5)])
    rng.shuffle(clients)
    for client in clients:
        call("addClient", client)
        call("deposit", client, rng.choice((100, 250, 400, 400, 700, 1000)))
    if rng.random() < 0.06:
        call("addProduct", "P", 1, 1)
        call("addContract", "P1", "P", 5)
        call("addContract", "X1", "X", 5)
        call("addClient", clients[0])
        call("deposit", "nobody", 5)
        call("withdraw", "nobody", 5)
        call("trade", "nobody", "P1", 1, 200)
        call("trade", clients[0], "X1", 1, 200)
        call("price", "X1", 5)
        call("status", "nobody")
    live = list(contracts)

    def trade(client, contract):
        call("trade", client, contract, rng.choice((-3, -2, -1, -1, 1, 1, 2, 3)), max(1, price[contract] + rng.choice((-40, -5, 0, 0, 0, 5, 40))))

    def move(contract):
        price[contract] = max(1, price[contract] + rng.choice((-150, -60, -25, -10, -1, 1, 10, 25, 60, 150)))
        return price[contract]

    for client in rng.sample(clients, len(clients)):
        for _ in range(rng.randint(1, 3)):
            trade(client, rng.choice(contracts))
    if rng.random() < 0.4:  # everybody holds the same contract, and its price jumps
        crowded, lots = rng.choice(contracts), rng.choice((-2, -1, 1, 2))
        for client in rng.sample(clients, len(clients)):
            call("trade", client, crowded, lots, price[crowded])
        for jump in (-150, 150):
            price[crowded] = max(1, price[crowded] + (jump if lots > 0 else -jump))
            last = stage >= 2 and rng.random() < 0.4 and crowded in live
            call("expire" if last else "price", crowded, price[crowded])
            if last:
                live.remove(crowded)
    steps = rng.randint(10, 45)
    later = rng.randrange(steps) if rng.random() < 0.2 else -1
    for step in range(steps):
        if step == later:  # a new contract and a new client in the middle of the day
            call("trade", clients[0], "N1", 1, 300)
            call("addContract", "N1", "N", 300)
            call("addContract", "N1", products[0], 300)
            contracts.append("N1")
            live.append("N1")
            price["N1"] = 300
            clients.append("zoe")
            call("trade", "zoe", "N1", 1, 300)
            call("addClient", "zoe")
            for client in (clients[0], "zoe"):
                trade(client, "N1")
        r = rng.random()
        client, contract = rng.choice(clients), rng.choice(contracts)
        if r < 0.28:
            trade(client, contract)
        elif r < 0.60:
            call("price", contract, move(contract))
        elif r < 0.72:
            call("deposit", client, rng.choice((1, 20, 50, 90, 200)))
        elif r < 0.82:
            call("withdraw", client, rng.choice((1, 30, 100, 250)))
        elif r < 0.87 and stage >= 2 and live:
            contract = rng.choice(live)
            live.remove(contract)
            call("expire", contract, move(contract) if rng.random() < 0.7 else price[contract])
        elif r < 0.875 and stage >= 2:
            call("expire", contract + "x", 100)
            call("addContract", contract, products[0], 100)
        elif r < 0.95:
            call("status", client)
        else:
            call("openCalls", rng.randint(1, 4))
    for client in clients:
        call("status", client)
    call("openCalls", 9)
    call("journal", rng.choice((0, 0, 0, 1, 3)))
    return {"init": [extra], "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    calls = []

    def call(method, *args):
        calls.append([method, list(args)])

    contracts = [f"P{n // 10}-{n % 10}" for n in range(3600)]
    price = dict.fromkeys(contracts, 1000)
    for n in range(360):
        call("addProduct", f"P{n}", 300, rng.choice((60, 100, 150)))
    for contract in contracts:
        call("addContract", contract, contract.partition("-")[0], 1000)
    firms = [f"F{n}" for n in range(6)]
    clients = [f"c{n}" for n in range(12_000 - len(firms))]
    for client in sorted(firms + clients, key=lambda name: rng.random()):
        call("addClient", client)
    for firm in firms:
        call("deposit", firm, rng.randint(60_000, 200_000))
    for client in clients:
        call("deposit", client, rng.randint(600, 1800))
    # Most contracts are held by all the firms, and by some other clients for a while.
    opening = [(firm, contract) for firm in firms for contract in contracts if rng.random() < 0.95]
    opening += [(client, rng.choice(contracts)) for client in clients for _ in range(rng.choice((1, 1, 2)))]
    rng.shuffle(opening)
    for client, contract in opening:
        call("trade", client, contract, rng.choice((-1, 1)), 1000)
    for n in range(48_000):
        contract = rng.choice(contracts)
        price[contract] += rng.choice((-60, -25, -5, 5, 25, 60))
        call("expire" if n % 200 == 199 else "price", contract, price[contract])
        if n % 8 == 0:
            client, lots = rng.choice(clients), rng.choice((-1, 1))
            call("trade", client, rng.choice(contracts), lots, 1000)
        if n % 8 == 1:
            call("deposit", rng.choice(clients), 200)
            call("withdraw", rng.choice(clients), rng.choice((100, 400)))
        if n % 8 == 2:
            call("status", rng.choice(firms))
            call("status", rng.choice(clients))
        if n % 8 == 3:
            call("openCalls", 3)
        if n % 8 == 4:
            call("trade", rng.choice(firms), contract, rng.choice((-1, 1)), price[contract])
        if n % 12_000 == 11_999:
            call("journal", rng.randint(100, 1000))
    call("journal", 0)
    return {"init": [10], "calls": calls}
