# stage: 1
# Finds a rule in the list of its pattern again each time one is removed.
def desks(lines):
    by_pattern, pattern_of, desk_of, answers = {}, {}, {}, []
    for line in lines:
        action, name, *rest = line.split()
        if action == "ADD":
            pattern_of[name], desk_of[name] = rest
            by_pattern.setdefault(rest[0], []).append(name)
        elif action == "REMOVE":
            by_pattern[pattern_of[name]].remove(name)
        else:
            patterns = [name] + [name[:length] + "*" for length in range(len(name), -1, -1)]
            live = next((by_pattern[p] for p in patterns if by_pattern.get(p)), None)
            answers.append(desk_of[live[-1]] if live else "-")
    return answers
