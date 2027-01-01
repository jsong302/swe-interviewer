from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, StrEnum


class Outcome(Enum):
    """How a run ended."""

    SUCCESS = "success"
    FAILURE = "failure"


class State(StrEnum):
    WAITING = "waiting"
    READY = "ready"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


@dataclass(eq=False)
class Job:
    """One job and what is known about its last result. Times come from the clock."""

    name: str
    order: int
    needs: list[Job]
    dependents: list[Job] = field(default_factory=list)
    state: State = State.WAITING  # kept right by `Status`
    is_running: bool = False
    outcome: Outcome | None = None  # of the last run that has ended
    started_at: int = 0  # when that run started
    inputs: list[int] = field(default_factory=list)  # the outputs of the needs at that moment
    output: str | None = None  # of the last run that succeeded
    version: int = 0  # goes up when the output changes
    asked_at: int = 0  # when somebody last asked for another run

    def outputs_needed(self) -> list[int]:
        return [need.version for need in self.needs]
