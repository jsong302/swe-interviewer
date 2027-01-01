from __future__ import annotations

from dataclasses import dataclass

from clock import Clock
from job import Job, Outcome


@dataclass(frozen=True)
class Run:
    number: int
    job: Job


class Runs:
    """Numbers the runs and keeps those that have not ended."""

    def __init__(self, clock: Clock) -> None:
        self._clock = clock
        self._started = 0
        self._going: dict[int, Run] = {}

    def start(self, job: Job) -> Run:
        self._started += 1
        run = Run(self._started, job)
        self._going[run.number] = run
        job.is_running = True
        return run

    def end(self, number: int, outcome: Outcome) -> bool:
        """Returns false if no such run is going on."""
        run = self._going.pop(number, None)
        if run is None:
            return False
        job = run.job
        job.is_running = False
        job.outcome = outcome
        job.built_at = self._clock.tick()
        if outcome is Outcome.SUCCESS:
            job.changed_at = job.built_at
        return True
