from __future__ import annotations

from collections.abc import Iterable, Iterator

from strategy import Strategy


class Registry:
    """All strategies, in the order they were added. A need must be added before what relies on it."""

    def __init__(self) -> None:
        self._by_name: dict[str, Strategy] = {}

    def add(self, name: str, needs: Iterable[str]) -> Strategy | None:
        found = [self._by_name.get(need) for need in needs]
        if name in self._by_name or None in found:
            return None
        strategy = Strategy(name, len(self._by_name), tuple(found))
        self._by_name[name] = strategy
        return strategy

    def find(self, name: str) -> Strategy | None:
        return self._by_name.get(name)

    def __iter__(self) -> Iterator[Strategy]:
        return iter(self._by_name.values())

    def dependents_of(self, strategy: Strategy) -> list[Strategy]:
        """The strategies that name this one among their needs."""
        return [other for other in self if strategy in other.needs]
