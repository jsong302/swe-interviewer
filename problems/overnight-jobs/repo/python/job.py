from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Outcome(Enum):
    """How a run ended."""

    SUCCESS = "success"
    FAILURE = "failure"


@dataclass(eq=False)
class Job:
    """One job and what is known about its last result. Times come from the clock."""

    name: str
    needs: list[Job]
    is_running: bool = False
    outcome: Outcome | None = None  # of the last run that has ended
    built_at: int = 0  # when that result was made
    changed_at: int = 0  # when the output last changed
    asked_at: int = 0  # when somebody last asked for another run
