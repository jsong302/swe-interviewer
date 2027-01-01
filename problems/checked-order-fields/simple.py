LIMITS = {"size": (1, 100), "price": (10, 5000), "shown": (1, 100)}


def run(count, steps):
    answers = []
    for i, (number, field, value) in enumerate(steps):
        low, high = LIMITS[field]
        if value is not None:
            answers.append("set" if low <= value <= high else f"{field} must be from {low} to {high}")
            continue
        good = [v for n, f, v in steps[:i] if (n, f) == (number, field) and v is not None and low <= v <= high]
        answers.append(good[-1] if good else "AttributeError")
    return {"answers": answers, "still in memory": 0}
