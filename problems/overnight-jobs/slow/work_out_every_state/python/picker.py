from __future__ import annotations

from job import Job, State
from jobs import Jobs
from status import state_of


class Picker:
    """Chooses the job for the next free machine."""

    def __init__(self, jobs: Jobs) -> None:
        self._jobs = jobs

    def choose(self) -> Job | None:
        return next((job for job in self._jobs if state_of(job) is State.READY), None)
