from journal import Journal
from registry import Registry
from strategy import Strategy


class Shutdown:
    """Stops strategies that have lost something they need."""

    def __init__(self, registry: Registry, journal: Journal) -> None:
        self._registry = registry
        self._journal = journal

    def stop_dependents(self, strategy: Strategy, now: int) -> list[str]:
        affected = sorted(self._up_dependents(strategy), key=lambda s: s.order, reverse=True)
        for dependent in affected:
            dependent.stop()
            self._journal.stopped(dependent, now)
        return [dependent.name for dependent in affected]

    def _up_dependents(self, strategy: Strategy) -> set[Strategy]:
        """Everything that is up and relies on the strategy, directly or through others."""
        found: set[Strategy] = set()
        to_visit = [strategy]
        while to_visit:
            for dependent in self._registry.dependents_of(to_visit.pop()):
                if dependent.is_up and dependent not in found:
                    found.add(dependent)
                    to_visit.append(dependent)
        return found
