def count_islands(rows, cols, cells):
    """After each step, starts again: every land cell takes the smallest label within reach."""

    def touch(a, b):
        across = abs(a[1] - b[1])
        return a[0] == b[0] and across in (1, cols - 1) or a[1] == b[1] and abs(a[0] - b[0]) == 1

    counts = []
    for step in range(1, len(cells) + 1):
        land = sorted({tuple(cell) for cell in cells[:step]})
        label = {cell: number for number, cell in enumerate(land)}
        pairs = [(a, b) for a in land for b in land if touch(a, b)]
        for _ in land:
            for a, b in pairs:
                label[a] = min(label[a], label[b])
        counts.append(len(set(label.values())))
    return counts
