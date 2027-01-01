from condition import Condition
from form import Form
from ladder import Ladder


class Level(Form):
    """Compares a number of the market with a limit."""

    def __init__(self, ladder: Ladder, above: bool, limit: int) -> None:
        self._ladder = ladder
        self._above = above
        self._step = limit + 1 if above else limit

    def value(self) -> bool | None:
        number = self._ladder.number
        return None if number is None else (number >= self._step) is self._above

    def attach(self, owner: Condition) -> None:
        self._ladder.add(self._step, owner)

    def detach(self, owner: Condition) -> None:
        self._ladder.remove(self._step, owner)
