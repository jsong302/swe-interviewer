# stage: 1
# Adds up all orders again for every price that could matter.
def opening(buys, sells, last):
    prices = {last}
    for limit, _ in buys:
        prices |= {limit, limit + 1}
    for limit, _ in sells:
        prices |= {limit - 1, limit}
    best, result = (0, 0, 0), [0, 0]
    for price in prices:
        wanted = sum(size for limit, size in buys if limit >= price)
        offered = sum(size for limit, size in sells if limit <= price)
        volume = min(wanted, offered)
        rank = (volume, -abs(wanted - offered), -abs(price - last))
        if volume and rank > best:
            best, result = rank, [price, volume]
    return result
