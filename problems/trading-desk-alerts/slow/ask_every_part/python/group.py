from condition import Condition
from form import Form


class Group(Form):
    """Several conditions together. One part with the decisive value is enough to settle it."""

    def __init__(self, parts: list[Condition], decisive: bool) -> None:
        self._parts = parts
        self._decisive = decisive

    def value(self) -> bool | None:
        unknown = False
        for part in self._parts:
            if part.value is self._decisive:
                return self._decisive
            if part.value is None:
                unknown = True
        return None if unknown else not self._decisive

    def attach(self, owner: Condition) -> None:
        for part in self._parts:
            part.used_by[owner] = 1

    def detach(self, owner: Condition) -> None:
        for part in self._parts:
            part.used_by.pop(owner, None)
