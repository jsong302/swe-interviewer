# stage: 1
# Cuts the finished line off the front of the list each time, which copies all the words that are left.
def layout(words, width):
    text, line_number = "", 0
    while words:
        count, used = 0, -1
        while count < len(words) and used + 1 + len(words[count]) <= width:
            used += 1 + len(words[count])
            count += 1
        line, words = words[:count], words[count:]
        line_number += 1
        if not words or count == 1:
            text += " ".join(line)
        else:
            narrow, extra = divmod(width - sum(map(len, line)), count - 1)
            for i, word in enumerate(line[:-1]):
                wide = i < extra if line_number % 2 else i >= count - 1 - extra
                text += word + " " * (narrow + wide)
            text += line[-1]
        if words:
            text += "\n"
    return text
