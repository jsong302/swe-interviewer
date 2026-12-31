from bisect import bisect_right
from collections import defaultdict


def prices(quotes, trades, oldest):
    # For each symbol, only the quotes that were the last one at the moment they arrived.
    arrivals, last_quotes = defaultdict(list), defaultdict(list)
    for symbol, made, arrived, price in quotes:
        known = last_quotes[symbol]
        if not known or made >= known[-1][0]:
            known.append((made, price))
            arrivals[symbol].append(arrived)

    answers = []
    for symbol, time in trades:
        position = bisect_right(arrivals.get(symbol, ()), time) - 1
        answer = -1
        if position >= 0:
            made, price = last_quotes[symbol][position]
            if time - made <= oldest:
                answer = price
        answers.append(answer)
    return answers
