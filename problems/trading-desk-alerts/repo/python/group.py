from condition import Condition


class Group(Condition):
    """`all` and `any`, which differ in their decisive value."""

    def __init__(self, parts: list[Condition], decisive: bool) -> None:
        self._parts = parts
        self._decisive = decisive

    def value(self) -> bool | None:
        for part in self._parts:
            value = part.value()
            if value is None or value is self._decisive:
                return value
        return not self._decisive
