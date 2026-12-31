# stage: 1
# Follows every route to its end.
def convert(currencies, offers, start, amount, target, most):
    by_sold = [[] for _ in range(currencies)]
    for sold, bought, rate, least in offers:
        by_sold[sold].append((bought, rate, least))
    best = (0, 0)
    routes = [(start, amount, 0)]
    while routes:
        currency, money, count = routes.pop()
        if currency == target and money:
            best = max(best, (money, -count))
        if count < most:
            for bought, rate, least in by_sold[currency]:
                if money >= least:
                    routes.append((bought, money * rate // 1_000_000, count + 1))
    return [best[0], -best[1]]
