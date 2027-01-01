from condition import Condition


class Opposite(Condition):
    """True while another condition is false, and the other way round."""

    def __init__(self, part: Condition) -> None:
        self._part = part

    def value(self) -> bool | None:
        value = self._part.value()
        return None if value is None else not value
