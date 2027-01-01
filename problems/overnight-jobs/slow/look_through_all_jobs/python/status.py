from __future__ import annotations

from heapq import heappop, heappush

from job import Job, Outcome, State


class Status:
    """Keeps the state of every job up to date."""

    def __init__(self) -> None:
        self._jobs: list[Job] = []

    def add(self, job: Job) -> None:
        self._jobs.append(job)
        self.refresh(job)

    def refresh(self, changed: Job) -> None:
        """Call this after any change to a job. It follows the change to every job behind it that is affected.

        A job's output changes only when a run ends, and a running job is not done. So other jobs notice a new output
        when the job becomes done. They are visited in the order added, and so each one after all that it needs.
        """
        due = [changed.order]
        while due:
            job = self._jobs[heappop(due)]
            before, after = job.state, _state_of(job)
            if before is after:
                continue
            job.state = after
            if State.DONE in (before, after):
                for dependent in job.dependents:
                    heappush(due, dependent.order)

    def count(self, state: State) -> int:
        return sum(job.state is state for job in self._jobs)

    def first_ready(self) -> Job | None:
        return next((job for job in self._jobs if job.state is State.READY), None)

    def failures(self) -> list[Job]:
        return [job for job in self._jobs if job.state is State.FAILED]


def _state_of(job: Job) -> State:
    """The state that follows from the job itself and the states of its needs."""
    if job.is_running:
        return State.RUNNING
    for need in job.needs:
        if need.state is not State.DONE:
            return State.WAITING
    if not _is_valid(job):
        return State.READY
    return State.DONE if job.outcome is Outcome.SUCCESS else State.FAILED


def _is_valid(job: Job) -> bool:
    """Whether the last result still counts, given what has happened since."""
    return job.outcome is not None and job.asked_at <= job.started_at and job.inputs == job.outputs_needed()
