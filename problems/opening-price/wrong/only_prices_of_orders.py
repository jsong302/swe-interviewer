# stage: 1
# Never tries a price that no order names.
def opening(buys, sells, last):
    prices = set()
    for limit, _ in buys:
        prices |= {limit}
    for limit, _ in sells:
        prices |= {limit}
    best, result = (0, 0, 0), [0, 0]
    for price in prices:
        wanted = sum(size for limit, size in buys if limit >= price)
        offered = sum(size for limit, size in sells if limit <= price)
        volume = min(wanted, offered)
        rank = (volume, -abs(wanted - offered), -abs(price - last))
        if volume and rank > best:
            best, result = rank, [price, volume]
    return result
