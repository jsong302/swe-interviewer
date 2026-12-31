def layout(words, width):
    """Finds each line by trying the longest one first, and hands out the spaces one at a time."""
    lines, rest = [], list(words)
    while rest:
        count = next(n for n in range(len(rest), 0, -1) if len(" ".join(rest[:n])) <= width)
        line, rest = rest[:count], rest[count:]
        if rest and count > 1:
            gaps = [" "] * (count - 1)
            order = list(range(count - 1))
            if len(lines) % 2 == 1:
                order.reverse()
            turn = 0
            while len("".join(line + gaps)) < width:
                gaps[order[turn % len(order)]] += " "
                turn += 1
            lines.append("".join(word + gap for word, gap in zip(line, gaps + [""])))
        else:
            lines.append(" ".join(line))
    return "\n".join(lines)
