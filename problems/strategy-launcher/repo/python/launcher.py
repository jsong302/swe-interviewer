from __future__ import annotations

from journal import Journal
from planner import Planner
from registry import Registry
from restarts import Restarts
from shutdown import Shutdown
from slots import Slots
from strategy import State


class Launcher:
    """Starts strategies in a safe order and brings them back when they die."""

    def __init__(self, slots: int, baseDelay: int, maxDelay: int, stableAfter: int, maxCrashes: int) -> None:
        self._registry = Registry()
        self._journal = Journal()
        self._slots = Slots(slots)
        self._restarts = Restarts(baseDelay, maxDelay, stableAfter, maxCrashes)
        self._planner = Planner(self._registry, self._slots, self._journal)
        self._shutdown = Shutdown(self._registry, self._journal)

    def add(self, name: str, needs: list[str]) -> bool:
        return self._registry.add(name, needs) is not None

    def tick(self, now: int) -> list[str]:
        return self._planner.start_due(now)

    def ready(self, name: str, now: int) -> bool:
        strategy = self._registry.find(name)
        if strategy is None or strategy.state is not State.STARTING:
            return False
        self._slots.give_back()
        strategy.mark_ready(now)
        return True

    def exited(self, name: str, now: int) -> list[str]:
        strategy = self._registry.find(name)
        if strategy is None or not strategy.is_up:
            return []
        if strategy.state is State.STARTING:
            self._slots.give_back()
        self._restarts.crashed(strategy, now)
        return self._shutdown.stop_dependents(strategy, now)

    def reset(self, name: str) -> bool:
        strategy = self._registry.find(name)
        if strategy is None or strategy.state is not State.FAILED:
            return False
        self._restarts.forgive(strategy)
        return True

    def state(self, name: str) -> str | None:
        strategy = self._registry.find(name)
        return None if strategy is None else strategy.state.value

    def journal(self, since: int) -> list[str]:
        return self._journal.since(since)
