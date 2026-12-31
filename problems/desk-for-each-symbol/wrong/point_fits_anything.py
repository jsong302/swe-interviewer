# stage: 1
import re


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
                if pattern[-1] != "*" and re.fullmatch(pattern, name):
                    rank = 1000
                elif pattern[-1] == "*" and re.match(pattern[:-1], name):
                    rank = len(pattern)
                else:
                    continue
                if rank >= best:
                    best, answer = rank, desk
            answers.append(answer)
    return answers
