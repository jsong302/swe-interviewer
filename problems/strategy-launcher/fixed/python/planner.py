from heapq import heappop, heappush

from journal import Journal
from slots import Slots
from strategy import Strategy


class Planner:
    """Chooses what to start.

    A strategy is offered each time the last thing but a delay or a slot stops blocking it. It moves from
    `_delayed` to `_due` when its delay is over. An offer can go stale while it waits, so it is checked
    again before the start."""

    def __init__(self, slots: Slots, journal: Journal) -> None:
        self._slots = slots
        self._journal = journal
        self._delayed: list[tuple[int, int, int, Strategy]] = []
        self._due: list[tuple[int, int, Strategy]] = []
        self._offers = 0  # makes every heap entry unique, so strategies are never compared

    def offer(self, strategy: Strategy) -> None:
        if strategy.may_run():
            self._offers += 1
            heappush(self._delayed, (strategy.retry_at, strategy.order, self._offers, strategy))

    def start_due(self, now: int) -> list[str]:
        while self._delayed and self._delayed[0][0] <= now:
            _, order, offer, strategy = heappop(self._delayed)
            heappush(self._due, (order, offer, strategy))
        started = []
        while self._due and self._slots.has_free():
            strategy = heappop(self._due)[-1]
            if strategy.can_start(now):
                self._slots.take()
                strategy.start()
                self._journal.started(strategy, now)
                started.append(strategy.name)
        return started
