from __future__ import annotations

from job import Job, Outcome
from jobs import Jobs
from status import is_valid


class Picker:
    """Chooses the job for the next free machine."""

    def __init__(self, jobs: Jobs) -> None:
        self._jobs = jobs

    def choose(self) -> Job | None:
        return next((job for job in self._jobs if self._may_start(job)), None)

    def _may_start(self, job: Job) -> bool:
        if job.is_running or is_valid(job):
            return False
        return all(need.outcome is Outcome.SUCCESS for need in job.needs)
