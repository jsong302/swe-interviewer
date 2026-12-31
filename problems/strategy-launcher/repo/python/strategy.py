from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class State(Enum):
    WAITING = "waiting"
    STARTING = "starting"
    RUNNING = "running"
    FAILED = "failed"


@dataclass(eq=False)
class Strategy:
    """One strategy, its state and its counters."""

    name: str
    order: int
    needs: tuple[Strategy, ...]
    state: State = State.WAITING
    crashes: int = 0
    retry_at: int = 0
    ready_at: int | None = None

    @property
    def is_up(self) -> bool:
        return self.state in (State.STARTING, State.RUNNING)

    def can_start(self, now: int) -> bool:
        return (
            self.state is State.WAITING
            and self.retry_at <= now
            and all(need.state is State.RUNNING for need in self.needs)
        )

    def start(self) -> None:
        self.state = State.STARTING

    def mark_ready(self, now: int) -> None:
        self.state = State.RUNNING
        self.ready_at = now

    def stop(self) -> None:
        self.state = State.WAITING
