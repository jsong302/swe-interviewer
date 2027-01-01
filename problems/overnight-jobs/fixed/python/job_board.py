from __future__ import annotations

from clock import Clock
from job import Outcome, State
from jobs import Jobs
from picker import Picker
from runs import Runs
from status import Status


class JobBoard:
    """Hands out the jobs of a night and keeps track of which results still count."""

    def __init__(self) -> None:
        self._clock = Clock()
        self._jobs = Jobs()
        self._runs = Runs(self._clock)
        self._status = Status()
        self._picker = Picker(self._status)

    def add(self, name: str, needs: list[str]) -> bool:
        job = self._jobs.add(name, needs)
        if job is None:
            return False
        self._status.add(job)
        return True

    def next(self) -> str | None:
        job = self._picker.choose()
        if job is None:
            return None
        run = self._runs.start(job)
        self._status.refresh(job)
        return f"{run.number} {job.name}"

    def done(self, run: int) -> bool:
        return self._end(run, Outcome.SUCCESS, f"run {run}")  # no digest has a space

    def doneWith(self, run: int, digest: str) -> bool:
        return self._end(run, Outcome.SUCCESS, digest)

    def failed(self, run: int) -> bool:
        return self._end(run, Outcome.FAILURE)

    def rerun(self, name: str) -> bool:
        job = self._jobs.find(name)
        if job is None:
            return False
        job.asked_at = self._clock.tick()
        self._status.refresh(job)
        return True

    def state(self, name: str) -> str | None:
        job = self._jobs.find(name)
        return None if job is None else job.state.value

    def counts(self) -> list[int]:
        """How many jobs are waiting, ready, running, done and failed."""
        return [self._status.count(state) for state in State]

    def failures(self) -> list[str]:
        return [job.name for job in self._status.failures()]

    def _end(self, run: int, outcome: Outcome, output: str | None = None) -> bool:
        job = self._runs.end(run, outcome, output)
        if job is None:
            return False
        self._status.refresh(job)
        return True
