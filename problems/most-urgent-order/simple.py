def run(actions):
    line, taken, last = [], [], None

    def take():
        if not line:
            return None
        top = max(urgency for _, urgency in line)
        place = [urgency for _, urgency in line].index(top)
        return line.pop(place)

    for name, *values in actions:
        if name == "put":
            line.append((values[0], values[1]))
        elif name == "put back":
            line.append(last)
        else:
            last = take()
            taken.append(last[0] if last else None)
    while line:
        taken.append(take()[0])
    return taken
