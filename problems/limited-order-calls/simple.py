def run(limit, calls):
    left = {"buy": limit, "sell": limit + 1}
    results, ran = [], 0
    for name, price, options in calls:
        size = options.get("size", 1)
        if left[name] == 0:
            results.append("LimitReached")
            continue
        ran += 1
        if size <= 0:
            results.append("ValueError")
        else:
            left[name] -= 1
            results.append(price * size if name == "buy" else -price * size)
    return {"results": results, "ran": ran, "about": ["buy", "Buy some shares.", "sell", "Sell some shares."]}
