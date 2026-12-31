# stage: 1
# Keeps the cells of each island, and moves all the others over to the first island that a new cell touches.
def count_islands(rows, cols, cells):
    island, members, counts = {}, {}, []
    for number, (row, col) in enumerate(cells):
        if (row, col) not in island:
            around = ((row - 1, col), (row + 1, col), (row, (col - 1) % cols), (row, (col + 1) % cols))
            touched = list(dict.fromkeys(island[cell] for cell in around if cell in island))
            home = touched[0] if touched else number
            members.setdefault(home, []).append((row, col))
            island[row, col] = home
            for other in touched[1:]:
                for cell in members[other]:
                    island[cell] = home
                members[home] += members.pop(other)
        counts.append(len(members))
    return counts
