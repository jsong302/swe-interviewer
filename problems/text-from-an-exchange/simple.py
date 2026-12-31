# Builds the correct messages around every possible body, and compares.
def decode(text):
    lines, at = [], 0
    while at < len(text):
        found = message_at(text, at)
        if found is None:
            at += 1
            continue
        body, message = found
        lines.append(describe(body))
        at += len(message)
    return lines


def whole(body, digits):
    start = f"8=X1|9={str(len(body)).rjust(digits, '0')}|{body}"
    return start + "10=" + str(sum(map(ord, start)) % 256).rjust(3, "0") + "|"


def message_at(text, at):
    if text[at : at + 7] != "8=X1|9=":
        return None
    first = text.find("|", at + 5) + 1
    for last in range(first, len(text)):
        if text[last : last + 3] == "10=":
            for digits in range(len(str(last - first)), 5):
                message = whole(text[first:last], digits)
                if text.startswith(message, at):
                    return text[first:last], message
    return None


def describe(body):
    symbol, *entries = body.split("|269=")
    line = symbol[3 : symbol.index("|")]
    for entry in entries:
        fields = entry.split("|")
        price = [f[4:] for f in fields[1:] if f.startswith("270=")]
        size = [f[4:] for f in fields[1:] if f.startswith("271=")]
        line += f" {fields[0]} {price[0]} {size[0] if size else '-'}"
    return line
