# Tries every whole price from the lowest limit to the highest, and removes the losers rule by rule.
def opening(buys, sells, last):
    left = []
    limits = [limit for limit, _ in buys + sells]
    for price in range(min(limits, default=0), max(limits, default=0) + 1):
        wanted = sum(size for limit, size in buys if limit >= price)
        offered = sum(size for limit, size in sells if limit <= price)
        left.append((price, min(wanted, offered), max(wanted, offered) - min(wanted, offered)))
    most = max(volume for _, volume, _ in left)
    if most == 0:
        return [0, 0]
    left = [x for x in left if x[1] == most]
    fewest = min(surplus for _, _, surplus in left)
    left = [price for price, _, surplus in left if surplus == fewest]
    nearest = min(abs(price - last) for price in left)
    (price,) = [price for price in left if abs(price - last) == nearest]
    return [price, most]
