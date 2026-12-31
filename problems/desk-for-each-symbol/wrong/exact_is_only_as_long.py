# stage: 1
# An exact rule and a star rule with the same letters count as equal.
def desks(lines):
    live, answers = {}, []
    for line in lines:
        action, name, *rest = line.split()
        if action == "ADD":
            live[name] = rest
        elif action == "REMOVE":
            del live[name]
        else:
            best, answer = -1, "-"
            for pattern, desk in live.values():
                if pattern == name:
                    rank = len(pattern)
                elif pattern[-1] == "*" and name.startswith(pattern[:-1]):
                    rank = len(pattern) - 1
                else:
                    continue
                if rank >= best:
                    best, answer = rank, desk
            answers.append(answer)
    return answers
