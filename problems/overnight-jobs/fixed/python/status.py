from __future__ import annotations

from heapq import heappop, heappush

from job import Job, Outcome, State


class Status:
    """Keeps the state of every job up to date."""

    def __init__(self) -> None:
        self._jobs: list[Job] = []
        self._by_state: dict[State, set[Job]] = {state: set() for state in State}
        self._ready: list[int] = []  # places in `_jobs`, earliest on top. Some are not ready any more.

    def add(self, job: Job) -> None:
        self._jobs.append(job)
        self._by_state[job.state].add(job)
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
            self._move(job, after)
            if State.DONE in (before, after):
                for dependent in job.dependents:
                    heappush(due, dependent.order)

    def count(self, state: State) -> int:
        return len(self._by_state[state])

    def first_ready(self) -> Job | None:
        while self._ready and self._jobs[self._ready[0]].state is not State.READY:
            heappop(self._ready)
        return self._jobs[self._ready[0]] if self._ready else None

    def failures(self) -> list[Job]:
        return sorted(self._by_state[State.FAILED], key=lambda job: job.order)

    def _move(self, job: Job, state: State) -> None:
        self._by_state[job.state].remove(job)
        self._by_state[state].add(job)
        job.state = state
        if state is State.READY:
            heappush(self._ready, job.order)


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
