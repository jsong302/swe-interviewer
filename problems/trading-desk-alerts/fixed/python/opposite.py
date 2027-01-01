from condition import Condition
from form import Form


class Opposite(Form):
    """True while another condition is false, and the other way round."""

    def __init__(self, part: Condition) -> None:
        self._part = part

    def value(self) -> bool | None:
        return None if self._part.value is None else not self._part.value

    def attach(self, owner: Condition) -> None:
        self._part.used_by[owner] = 1

    def detach(self, owner: Condition) -> None:
        del self._part.used_by[owner]
