import re
from collections import defaultdict

TOKEN = re.compile(r"\d+|[a-z]+|[-+*/()]")
SIGN = "~"  # a minus in front of a value, to tell it from the minus between two values
PRIORITY = {"+": 1, "-": 1, "*": 2, "/": 2, SIGN: 3}


def _divide(a, b):
    if b == 0:
        return None
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient


APPLY = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": _divide,
}


def _steps_of(text):
    """The numbers, names and operators in the order of work: each operator after its operands."""
    steps, waiting = [], []  # waiting: operators and open brackets
    value_next = True
    for token in TOKEN.findall(text):
        if token.isdigit() or token.isalpha():
            steps.append(int(token) if token.isdigit() else token)
            value_next = False
        elif token == "(":
            waiting.append(token)
        elif token == ")":
            while waiting[-1] != "(":
                steps.append(waiting.pop())
            waiting.pop()
        elif value_next:
            if token == "-":
                waiting.append(SIGN)
        else:
            while waiting and waiting[-1] != "(" and PRIORITY[waiting[-1]] >= PRIORITY[token]:
                steps.append(waiting.pop())
            waiting.append(token)
            value_next = True
    return steps + waiting[::-1]


class Calculator:
    def __init__(self):
        self._steps = {}  # name -> steps of its text
        self._values = {}  # name -> value, or None; only for names worked out since their last change
        self._users = defaultdict(set)  # name -> names whose value was worked out from it

    def evaluate(self, text):
        return self._run(_steps_of(text), None)

    def define(self, name, text):
        self._forget(name)
        for used in self._steps.get(name, ()):
            if used in self._users:
                self._users[used].discard(name)
        self._steps[name] = _steps_of(text)

    def _forget(self, name):
        """Drops the value of this name and every value that was worked out from it."""
        waiting = [name]
        while waiting:
            name = waiting.pop()
            if name in self._values:  # otherwise the values that use it are gone already
                del self._values[name]
                waiting.extend(self._users.pop(name, ()))

    def _value_of(self, name):
        if name not in self._values:
            self._values[name] = None  # what a name sees if it leads back to itself, or was never defined
            if name in self._steps:
                self._values[name] = self._run(self._steps[name], name)
        return self._values[name]

    def _run(self, steps, user):
        """The value of these steps. `user` is the name they belong to, if any."""
        stack = []
        for step in steps:
            if isinstance(step, int):
                stack.append(step)
            elif step == SIGN:
                value = stack.pop()
                stack.append(None if value is None else -value)
            elif step in APPLY:
                right, left = stack.pop(), stack.pop()
                stack.append(None if left is None or right is None else APPLY[step](left, right))
            else:
                if user is not None:
                    self._users[step].add(user)
                stack.append(self._value_of(step))
        return stack[0]
