# Lets the clock run ms by ms and keeps what is known.
def prices(quotes, trades, oldest):
    answers, last = [-1] * len(trades), {}
    for now in range(max([row[2] for row in quotes] + [row[1] for row in trades], default=0) + 1):
        for symbol, made, arrived, price in quotes:
            if arrived == now and (symbol not in last or last[symbol][0] <= made):
                last[symbol] = (made, price)
        for i, (symbol, time) in enumerate(trades):
            if time == now and symbol in last and last[symbol][0] >= now - oldest:
                answers[i] = last[symbol][1]
    return answers
