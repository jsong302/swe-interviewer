# stage: 1
# Reads the quotes again for every trade.
def prices(quotes, trades, oldest):
    answers = []
    for wanted, time in trades:
        newest, answer = time - oldest, -1
        for symbol, made, arrived, price in quotes:
            if arrived > time:
                break
            if symbol == wanted and made >= newest:
                newest, answer = made, price
        answers.append(answer)
    return answers
