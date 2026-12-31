# stage: 1
# At each step considers only two choices: keep the position, or trade all the way to the target.
def cheapest(targets, buy, sell, ticket, risk, limit):
    if not targets:
        return 0
    costs = {0: 0}
    for i, target in enumerate(targets):
        reachable = 0 if i == len(targets) - 1 else max(-limit, min(limit, target))
        after = {}
        for held, cost in costs.items():
            for new in {held, reachable}:
                lots = new - held
                trade = 0 if not lots else ticket + (lots * buy[i] if lots > 0 else -lots * sell[i])
                total = cost + trade + risk * abs(new - target)
                after[new] = min(after.get(new, total), total)
        costs = after
    return costs[0]
