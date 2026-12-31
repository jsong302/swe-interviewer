from collections.abc import Iterable

from journal import Journal
from registry import Registry
from slots import Slots
from strategy import State, Strategy


class Shutdown:
    """Stops strategies that have lost something they need, or that an operator holds."""

    def __init__(self, registry: Registry, slots: Slots, journal: Journal) -> None:
        self._registry = registry
        self._slots = slots
        self._journal = journal

    def stop_dependents(self, strategy: Strategy, now: int) -> list[str]:
        return self._stop_all(self._up_dependents(strategy), now)

    def stop_with_dependents(self, strategy: Strategy, now: int) -> list[str]:
        if not strategy.is_up:
            return []
        return self._stop_all(self._up_dependents(strategy) | {strategy}, now)

    def _stop_all(self, affected: Iterable[Strategy], now: int) -> list[str]:
        latest_first = sorted(affected, key=lambda s: s.order, reverse=True)
        for strategy in latest_first:
            if strategy.state is State.STARTING:
                self._slots.give_back()
            strategy.stop()
            self._journal.stopped(strategy, now)
        return [strategy.name for strategy in latest_first]

    def _up_dependents(self, strategy: Strategy) -> set[Strategy]:
        """Everything that is up and relies on the strategy, directly or through others.

        What is up has all its needs up, so the search never has to pass through something that is down."""
        found: set[Strategy] = set()
        to_visit = [strategy]
        while to_visit:
            for dependent in self._registry.dependents_of(to_visit.pop()):
                if dependent.is_up and dependent not in found:
                    found.add(dependent)
                    to_visit.append(dependent)
        return found
