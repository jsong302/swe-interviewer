from journal import Journal
from registry import Registry
from slots import Slots


class Planner:
    """Chooses what to start."""

    def __init__(self, registry: Registry, slots: Slots, journal: Journal) -> None:
        self._registry = registry
        self._slots = slots
        self._journal = journal

    def start_due(self, now: int) -> list[str]:
        started = []
        for strategy in self._registry:
            if not self._slots.has_free():
                break
            if strategy.can_start(now):
                self._slots.take()
                strategy.start()
                self._journal.started(strategy, now)
                started.append(strategy.name)
        return started

    def offer(self, strategy):
        """Nothing to do: every tick looks at everything."""
