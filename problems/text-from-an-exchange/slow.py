# stage: 1
# Cuts what has been read off the front of the text.
import re


def decode(text):
    lines = []
    while "8=X1|" in text:
        text = text[text.index("8=X1|") :]
        header = re.match(r"8=X1\|9=(\d{1,4})\|", text)
        end = header.end() + int(header[1]) if header else 0
        good = header and re.match(r"10=\d{3}\|", text[end : end + 7])
        if good and sum(map(ord, text[:end])) % 256 == int(text[end + 3 : end + 6]):
            lines.append(describe(text[header.end() : end]))
            text = text[end + 7 :]
        else:
            text = text[1:]
    return lines


def describe(body):
    words = []
    for field in body[:-1].split("|"):
        tag, value = field.split("=", 1)
        if tag == "55":
            words.append(value)
        elif tag == "269":
            words += [value, "-", "-"]
        elif tag in ("270", "271"):
            words[-2 if tag == "270" else -1] = value
    return " ".join(words)
