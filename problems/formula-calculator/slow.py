# stage: 3
import re


class Calculator:
    """Keeps values between calls, and forgets all of them whenever a text changes."""

    def __init__(self):
        self.tokens, self.values = {}, {}

    def define(self, name, text):
        self.tokens[name] = self._split(text)
        self.values.clear()

    def evaluate(self, text):
        return self._sum(self._split(text), [0])

    def _split(self, text):
        return re.findall(r"\d+|[a-z]+|\S", text)

    def _sum(self, tokens, at):
        value = self._product(tokens, at)
        while at[0] < len(tokens) and tokens[at[0]] in "+-":
            op = tokens[at[0]]
            at[0] += 1
            other = self._product(tokens, at)
            value = None if value is None or other is None else value + other if op == "+" else value - other
        return value

    def _product(self, tokens, at):
        value = self._atom(tokens, at)
        while at[0] < len(tokens) and tokens[at[0]] in "*/":
            op = tokens[at[0]]
            at[0] += 1
            other = self._atom(tokens, at)
            if value is None or other is None or op == "/" and other == 0:
                value = None
            elif op == "*":
                value *= other
            else:
                value = abs(value) // abs(other) * (1 if (value < 0) == (other < 0) else -1)
        return value

    def _atom(self, tokens, at):
        token = tokens[at[0]]
        at[0] += 1
        if token == "(":
            value = self._sum(tokens, at)
            at[0] += 1
            return value
        if token in "+-":
            value = self._atom(tokens, at)
            return -value if token == "-" and value is not None else value
        if token.isdigit():
            return int(token)
        if token not in self.values:
            self.values[token] = None
            if token in self.tokens:
                self.values[token] = self._sum(self.tokens[token], [0])
        return self.values[token]
