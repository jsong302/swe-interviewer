# stage: 1
# Puts all the spare spaces into one gap.
def layout(words, width):
    lines = []
    line, letters = [], 0  # the words of the current line, and their length without spaces
    for word in words:
        if letters + len(line) + len(word) > width:  # one space for each word already in the line
            lines.append(spread(line, width - letters, wide_on_left=len(lines) % 2 == 0))
            line, letters = [], 0
        line.append(word)
        letters += len(word)
    lines.append(" ".join(line))
    return "\n".join(lines)


def spread(line, spaces, wide_on_left):
    gaps = len(line) - 1
    if gaps == 0:
        return line[0]
    narrow, extra = divmod(spaces, gaps)
    widest = 0 if wide_on_left else gaps - 1
    parts = [word + " " * (narrow + extra if i == widest else narrow) for i, word in enumerate(line[:-1])]
    return "".join(parts) + line[-1]
