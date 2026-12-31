# stage: 1
# Leaves out the late quotes, but then looks from the end of the day for every trade.
from collections import defaultdict


def prices(quotes, trades, oldest):
    kept = defaultdict(list)
    for symbol, made, arrived, price in quotes:
        if not kept[symbol] or made >= kept[symbol][-1][0]:
            kept[symbol].append((made, arrived, price))
    answers = []
    for symbol, time in trades:
        answer = -1
        for made, arrived, price in reversed(kept[symbol]):
            if arrived <= time:
                if time - made <= oldest:
                    answer = price
                break
        answers.append(answer)
    return answers
