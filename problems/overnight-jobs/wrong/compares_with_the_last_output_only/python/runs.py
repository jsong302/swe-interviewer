from __future__ import annotations

from dataclasses import dataclass

from clock import Clock
from job import Job, Outcome


@dataclass(frozen=True)
class Run:
    number: int
    job: Job
    started_at: int
    inputs: list[int]


class Runs:
    """Numbers the runs and keeps those that have not ended."""

    def __init__(self, clock: Clock) -> None:
        self._clock = clock
        self._started = 0
        self._going: dict[int, Run] = {}

    def start(self, job: Job) -> Run:
        self._started += 1
        run = Run(self._started, job, self._clock.tick(), job.outputs_needed())
        self._going[run.number] = run
        job.is_running = True
        return run

    def end(self, number: int, outcome: Outcome, output: str | None = None) -> Job | None:
        """Returns the job, or none if no such run is going on. A run that failed has left the old output in place."""
        run = self._going.pop(number, None)
        if run is None:
            return None
        job = run.job
        job.is_running = False
        job.outcome = outcome
        job.started_at = run.started_at
        job.inputs = run.inputs
        if outcome is Outcome.SUCCESS:
            if output != job.output:
                job.version += 1
            job.output = output
        return job
