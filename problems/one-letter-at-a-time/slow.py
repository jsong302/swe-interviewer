# stage: 1
# Compares each word with all the words that have not been used yet.
def chain(start, end, words):
    came_from, layer, unused = {start: None}, [start], sorted(words)
    while layer and end not in came_from:
        next_layer = []
        for word in layer:
            rest = []
            for other in unused:
                if sum(a != b for a, b in zip(word, other)) == 1:
                    came_from.setdefault(other, word)
                    next_layer.append(other)
                else:
                    rest.append(other)
            unused = rest
        layer = next_layer
    if end not in came_from:
        return []
    best = [end]
    while best[-1] != start:
        best.append(came_from[best[-1]])
    return best[::-1]
