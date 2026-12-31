# stage: 1
# Steps over the rules that have ended again for every question.
def desks(lines):
    by_pattern, live, answers = {}, set(), []
    for line in lines:
        action, name, *rest = line.split()
        if action == "ADD":
            by_pattern.setdefault(rest[0], []).append((name, rest[1]))
            live.add(name)
        elif action == "REMOVE":
            live.remove(name)
        else:
            answer = "-"
            for pattern in [name] + [name[:length] + "*" for length in range(len(name), -1, -1)]:
                found = next((desk for rule, desk in reversed(by_pattern.get(pattern, [])) if rule in live), None)
                if found:
                    answer = found
                    break
            answers.append(answer)
    return answers
