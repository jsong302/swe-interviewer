from __future__ import annotations

from job import Job
from status import Status


class Picker:
    """Chooses the job for the next free machine."""

    def __init__(self, status: Status) -> None:
        self._status = status

    def choose(self) -> Job | None:
        return self._status.first_ready()
