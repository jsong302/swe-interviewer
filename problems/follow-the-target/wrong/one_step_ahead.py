# stage: 1
# Makes the cheapest move at each step without looking further ahead.
def cheapest(targets, buy, sell, ticket, risk, limit):
    held = total = 0
    for i, target in enumerate(targets):
        choices = []
        for new in range(-limit, limit + 1) if i < len(targets) - 1 else [0]:
            lots = new - held
            trade = 0 if not lots else ticket + (lots * buy[i] if lots > 0 else -lots * sell[i])
            choices.append((trade + risk * abs(new - target), abs(lots), new))
        cost, _, held = min(choices)
        total += cost
    return total
