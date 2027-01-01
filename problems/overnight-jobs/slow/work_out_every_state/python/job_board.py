from __future__ import annotations

from clock import Clock
from job import Outcome, State
from jobs import Jobs
from picker import Picker
from runs import Runs
from status import state_of


class JobBoard:
    """Hands out the jobs of a night and keeps track of which results still count."""

    def __init__(self) -> None:
        self._clock = Clock()
        self._jobs = Jobs()
        self._runs = Runs(self._clock)
        self._picker = Picker(self._jobs)

    def add(self, name: str, needs: list[str]) -> bool:
        return self._jobs.add(name, needs) is not None

    def next(self) -> str | None:
        job = self._picker.choose()
        if job is None:
            return None
        run = self._runs.start(job)
        return f"{run.number} {job.name}"

    def done(self, run: int) -> bool:
        return self._runs.end(run, Outcome.SUCCESS, f"run {run}") is not None

    def doneWith(self, run: int, digest: str) -> bool:
        return self._runs.end(run, Outcome.SUCCESS, digest) is not None

    def failed(self, run: int) -> bool:
        return self._runs.end(run, Outcome.FAILURE) is not None

    def rerun(self, name: str) -> bool:
        job = self._jobs.find(name)
        if job is None:
            return False
        job.asked_at = self._clock.tick()
        return True

    def state(self, name: str) -> str | None:
        job = self._jobs.find(name)
        return None if job is None else state_of(job).value

    def counts(self) -> list[int]:
        """How many jobs are waiting, ready, running, done and failed."""
        states = [state_of(job) for job in self._jobs]
        return [states.count(state) for state in State]

    def failures(self) -> list[str]:
        return [job.name for job in self._jobs if state_of(job) is State.FAILED]
