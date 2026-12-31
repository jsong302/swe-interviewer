# stage: 1
# Uses a quote from the moment it was made, before anybody here could know it.
def prices(quotes, trades, oldest):
    answers = []
    for wanted, time in trades:
        newest, answer = time - oldest, -1
        for symbol, made, arrived, price in quotes:
            if made > time:
                continue
            if symbol == wanted and made >= newest:
                newest, answer = made, price
        answers.append(answer)
    return answers
