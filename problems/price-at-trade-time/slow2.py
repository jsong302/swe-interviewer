# stage: 1
# Reads backwards from the trade, and stops when nothing better can come.
from bisect import bisect_right
from collections import defaultdict


def prices(quotes, trades, oldest):
    by_symbol, arrivals = defaultdict(list), defaultdict(list)
    for symbol, made, arrived, price in quotes:
        by_symbol[symbol].append((made, price))
        arrivals[symbol].append(arrived)
    answers = []
    for symbol, time in trades:
        rows, times = by_symbol[symbol], arrivals[symbol]
        newest, answer = time - oldest - 1, -1
        for i in range(bisect_right(times, time) - 1, -1, -1):
            if times[i] <= newest:
                break
            if rows[i][0] > newest:
                newest, answer = rows[i]
        answers.append(answer)
    return answers
