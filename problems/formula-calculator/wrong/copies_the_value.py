# stage: 3
import re


class Calculator:
    """Works out the innermost brackets first, again and again, and keeps nothing between calls."""

    def __init__(self):
        self.texts = {}

    def define(self, name, text):
        self.texts[name] = str(self.evaluate(text)) if self.evaluate(text) is not None else text

    def evaluate(self, text, inside=()):
        # Every value is a list of one item, so that it is never mistaken for an operator.
        row = []
        for token in re.findall(r"[0-9]+|[a-z]+|\S", text):
            if token.isdigit():
                row.append([int(token)])
            elif token.isalpha():
                known = token in self.texts and token not in inside
                row.append([self.evaluate(self.texts[token], (*inside, token)) if known else None])
            else:
                row.append(token)
        while "(" in row:
            close = row.index(")")
            start = max(i for i in range(close) if row[i] == "(")
            row[start : close + 1] = [self._flat(row[start + 1 : close])]
        return self._flat(row)[0]

    def _flat(self, row):
        """The value of a row without brackets."""
        i = len(row) - 2
        while i >= 0:  # signs, from the right
            if row[i] in ("+", "-") and (i == 0 or isinstance(row[i - 1], str)):
                value = row[i + 1][0]
                row[i : i + 2] = [[-value if row[i] == "-" and value is not None else value]]
            i -= 1
        for level in ("*/", "+-"):
            i = 1
            while i < len(row):
                if row[i] in level:
                    row[i - 1 : i + 2] = [[self._pair(row[i - 1][0], row[i], row[i + 1][0])]]
                else:
                    i += 2
        return row[0]

    def _pair(self, a, op, b):
        if a is None or b is None or op == "/" and b == 0:
            return None
        if op == "/":
            return (a - (abs(a) % abs(b)) * (1 if a > 0 else -1)) // b
        return a + b if op == "+" else a - b if op == "-" else a * b
