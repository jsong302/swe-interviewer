# stage: 1
# Tries `last` as well, but misses the prices just beside an order.
def opening(buys, sells, last):
    prices = {last}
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
