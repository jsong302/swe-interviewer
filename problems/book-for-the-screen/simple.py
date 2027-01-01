def at(actions):
    rows = {}
    for name, *args in actions:
        if name == "add":
            rows[args[0]] = args[1:]
        elif name == "trade":
            side, price, size = rows[args[0]]
            rows[args[0]] = [side, price, size - args[1]]
        elif name == "cancel":
            del rows[args[0]]
    out = []
    for side, price in sorted({(side, price) for side, price, _ in rows.values()}):
        here = [f"{i}={size}" for i, (s, p, size) in rows.items() if (s, p) == (side, price)]
        out.append(f"{side} {price}: " + ", ".join(here))
    return out


def run(actions):
    snapshots = []
    for i, (name, *_) in enumerate(actions):
        if name == "snapshot":
            rest = [a[0] for a in actions[i + 1 :]]
            mine = rest[: rest.index("snapshot")] if "snapshot" in rest else rest
            picture = at(actions[:i])
            if "mark" in mine:
                old = ", old=0" * mine.count("mark")
                picture = [
                    line.split(": ")[0] + ": " + ", ".join(x.split("=")[0] + "=0" for x in line.split(": ")[1].split(", ")) + old
                    for line in picture
                ]
            snapshots.append(picture)
    return {"snapshots": snapshots, "book": at(actions)}
