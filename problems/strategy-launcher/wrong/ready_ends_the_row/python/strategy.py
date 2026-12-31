from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class State(Enum):
    WAITING = "waiting"
    STARTING = "starting"
    RUNNING = "running"
    FAILED = "failed"


@dataclass(eq=False)
class Strategy:
    """One strategy, its state and its counters.

    `held` sits beside the state, not in it, so that a hold cannot lose a failure or a delay."""

    name: str
    order: int
    needs: tuple[Strategy, ...]
    dependents: list[Strategy] = field(default_factory=list)
    state: State = State.WAITING
    held: bool = False
    crashes: int = 0
    retry_at: int = 0
    ready_at: int | None = None  # in the current run only

    @property
    def is_up(self) -> bool:
        return self.state in (State.STARTING, State.RUNNING)

    def may_run(self) -> bool:
        """Whether only a delay or a slot can keep this strategy from starting."""
        return (
            self.state is State.WAITING
            and not self.held
            and all(need.state is State.RUNNING for need in self.needs)
        )

    def can_start(self, now: int) -> bool:
        return self.retry_at <= now and self.may_run()

    def start(self) -> None:
        self.state = State.STARTING
        self.ready_at = None

    def mark_ready(self, now: int) -> None:
        self.state = State.RUNNING
        self.ready_at = now
        self.crashes = 0

    def stop(self) -> None:
        self.state = State.WAITING
