# stage: 1
# Goes back from the latest quote made before the trade to one that had arrived.
from bisect import bisect_right
from collections import defaultdict


def prices(quotes, trades, oldest):
    by_symbol = defaultdict(list)
    for row, (symbol, made, arrived, price) in enumerate(quotes):
        by_symbol[symbol].append((made, row, arrived, price))
    for rows in by_symbol.values():
        rows.sort()
    answers = []
    for symbol, time in trades:
        rows, answer = by_symbol[symbol], -1
        for i in range(bisect_right(rows, (time, len(quotes))) - 1, -1, -1):
            made, _, arrived, price = rows[i]
            if time - made > oldest:
                break
            if arrived <= time:
                answer = price
                break
        answers.append(answer)
    return answers
