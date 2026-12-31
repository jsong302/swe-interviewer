from heapq import heappop, heappush


def cheapest(targets, buy, sell, ticket, risk, limit):
    """Tries the cheapest unfinished plan first, until one is complete."""
    plans, seen = [(0, 0, 0)], set()  # cost, steps done, position
    while True:
        cost, step, held = heappop(plans)
        if step == len(targets):
            if held == 0:
                return cost
            continue
        if (step, held) in seen:
            continue
        seen.add((step, held))
        for new in range(-limit, limit + 1):
            lots = new - held
            trade = 0 if lots == 0 else ticket + (lots * buy[step] if lots > 0 else -lots * sell[step])
            heappush(plans, (cost + trade + risk * abs(new - targets[step]), step + 1, new))
