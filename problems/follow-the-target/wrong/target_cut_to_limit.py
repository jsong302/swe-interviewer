# stage: 1
from math import inf


def cheapest(targets, buy, sell, ticket, risk, limit):
    size = 2 * limit + 1  # slot s stands for position s - limit
    cost = [inf] * size  # lowest cost so far of standing at each position
    cost[limit] = 0
    for target, buy_cost, sell_cost in zip(targets, buy, sell):
        # Lowest cost of reaching each slot one lot at a time, leaving out the ticket.
        traded = cost[:]
        for slot in range(1, size):
            bought = traded[slot - 1] + buy_cost
            if bought < traded[slot]:
                traded[slot] = bought
        for slot in reversed(range(size - 1)):
            sold = traded[slot + 1] + sell_cost
            if sold < traded[slot]:
                traded[slot] = sold

        lowest_gap = -limit - max(-limit, min(limit, target))  # from the target to the lowest position
        cost = [min(stay, moved + ticket) + risk * abs(lowest_gap + slot) for slot, (stay, moved) in enumerate(zip(cost, traded))]
    return cost[limit]
