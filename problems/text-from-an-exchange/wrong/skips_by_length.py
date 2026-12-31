# stage: 1
# After a damaged message, trusts its length to find the next one.
import re

START = "8=X1|"
HEADER = re.compile(r"8=X1\|9=(\d{1,4})\|")
TRAILER = re.compile(r"10=(\d{3})\|")


def decode(text):
    lines = []
    at = text.find(START)
    while at >= 0:
        message = message_at(text, at)
        header = HEADER.match(text, at)
        if message:
            body, end = message
            lines.append(describe(body))
        else:
            end = header.end() + int(header[1]) + 7 if header else at + 1
        at = text.find(START, end)
    return lines


def message_at(text, at):
    """The body and the end of the valid message that starts here, or None."""
    header = HEADER.match(text, at)
    if not header:
        return None
    body_end = header.end() + int(header[1])
    trailer = TRAILER.match(text, body_end)
    if not trailer or sum(text[at:body_end].encode()) % 256 != int(trailer[1]):
        return None
    return text[header.end() : body_end], trailer.end()


def describe(body):
    words = []
    for field in body.removesuffix("|").split("|"):
        tag, value = field.split("=", 1)
        if tag == "55":
            words.append(value)
        elif tag == "269":
            words += [value, "-", "-"]  # price and size follow in either order
        elif tag == "270":
            words[-2] = value
        elif tag == "271":
            words[-1] = value
    return " ".join(words)
