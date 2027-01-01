from condition import Condition
from form import Form


class Group(Form):
    """Several conditions together. One part with the decisive value is enough to settle it."""

    def __init__(self, parts: list[Condition], decisive: bool) -> None:
        self._parts = parts  # as often as the text names each of them
        self._decisive = decisive
        self._values: dict[bool | None, int] = {True: 0, False: 0, None: 0}  # how many parts have each
        for part in parts:
            self._values[part.value] += 1

    def value(self) -> bool | None:
        if self._values[self._decisive]:
            return self._decisive
        return None if self._values[None] else not self._decisive

    def attach(self, owner: Condition) -> None:
        for part in self._parts:
            part.used_by[owner] = part.used_by.get(owner, 0) + 1

    def detach(self, owner: Condition) -> None:
        for part in self._parts:
            part.used_by.pop(owner, None)

    def part_changed(self, before: bool | None, now: bool | None, times: int) -> None:
        self._values[before] -= times
        self._values[now] += times
