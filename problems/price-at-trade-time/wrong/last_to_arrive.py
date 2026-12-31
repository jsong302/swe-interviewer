# stage: 1
# Takes the quote that arrived last, even when it is an old one.
def prices(quotes, trades, oldest):
    answers = []
    for wanted, time in trades:
        newest, answer = time - oldest, -1
        for symbol, made, arrived, price in quotes:
            if arrived > time:
                break
            if symbol == wanted and made >= newest:
                answer = price
        answers.append(answer)
    return answers
