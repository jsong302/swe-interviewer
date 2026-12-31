# stage: 1
# For every position, tries every position it could have come from.
def cheapest(targets, buy, sell, ticket, risk, limit):
    held = range(-limit, limit + 1)
    cost = {0: 0}
    for target, up, down in zip(targets, buy, sell):
        cost = {
            new: risk * abs(new - target)
            + min(c if old == new else c + ticket + ((new - old) * up if new > old else (old - new) * down) for old, c in cost.items())
            for new in held
        }
    return cost[0]
