def read(prices):
    print("open", len(prices))
    for price in prices:
        yield price
    print("close")


prices = [4, 6, 9]
least = 5
rows = read(prices)
picked = (price for price in rows if price >= least)

prices.append(7)
least = 8
print("start")
print(next(picked))

prices.append(3)
print(list(rows))
print(list(picked), sum(rows))
