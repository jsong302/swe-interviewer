from enum import StrEnum

from job import Job, Outcome


class State(StrEnum):
    WAITING = "waiting"
    READY = "ready"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


def state_of(job: Job) -> State:
    if job.is_running:
        return State.RUNNING
    if any(state_of(need) is not State.DONE for need in job.needs):
        return State.WAITING
    if not is_valid(job):
        return State.READY
    return State.DONE if job.outcome is Outcome.SUCCESS else State.FAILED


def is_valid(job: Job) -> bool:
    """Whether the last result still counts, given what has happened since."""
    if job.outcome is None or job.asked_at > job.built_at:
        return False
    return all(need.changed_at < job.built_at for need in job.needs)
