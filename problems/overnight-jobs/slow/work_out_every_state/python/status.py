from job import Job, Outcome, State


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
    if job.outcome is None or job.asked_at > job.started_at:
        return False
    return job.inputs == job.outputs_needed()
