# stage: 1
# Widens the last line like the others.
def layout(words, width):
    lines = []
    line, letters = [], 0  # the words of the current line, and their length without spaces
    for word in words:
        if letters + len(line) + len(word) > width:  # one space for each word already in the line
            lines.append(spread(line, width - letters, wide_on_left=len(lines) % 2 == 0))
            line, letters = [], 0
        line.append(word)
        letters += len(word)
    if line:
        lines.append(spread(line, width - letters, wide_on_left=len(lines) % 2 == 0))
    return "\n".join(lines)


def spread(line, spaces, wide_on_left):
    gaps = len(line) - 1
    if gaps == 0:
        return line[0]
    narrow, extra = divmod(spaces, gaps)
    if wide_on_left:
        first, left, right = extra, narrow + 1, narrow
    else:
        first, left, right = gaps - extra, narrow, narrow + 1
    # `first` gaps have the width `left`, and the rest have the width `right`.
    parts = [word + " " * (left if i < first else right) for i, word in enumerate(line[:-1])]
    return "".join(parts) + line[-1]
