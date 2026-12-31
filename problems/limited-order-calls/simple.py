def run(limit, calls):
    left = {"buy": limit, "sell": limit}
    results, ran = [], 0
    for name, args, options in calls:
        given = {"size": 1, **dict(zip(("price", "size", "fee"), args)), **options}
        price, size, fee = given["price"], given["size"], given.get("fee", 0)
        if left[name] == 0:
            results.append("LimitReached")
            continue
        ran += 1
        if size <= 0:
            results.append("ValueError")
        else:
            left[name] -= 1
            results.append(price * size if name == "buy" else -price * size - fee)
    return {"results": results, "ran": ran, "about": ["buy", "Buy some shares.", "sell", "Sell some shares."]}
