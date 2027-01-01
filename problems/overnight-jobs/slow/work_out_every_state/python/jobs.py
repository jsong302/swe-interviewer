from __future__ import annotations

from collections.abc import Iterator

from job import Job


class Jobs:
    """All jobs, in the order they were added. A job is always added after everything it needs."""

    def __init__(self) -> None:
        self._by_name: dict[str, Job] = {}

    def add(self, name: str, needs: list[str]) -> Job | None:
        """Returns the new job, or none if the name is taken or a need is unknown."""
        if name in self._by_name or any(need not in self._by_name for need in needs):
            return None
        job = Job(name, len(self._by_name), [self._by_name[need] for need in needs])
        self._by_name[name] = job
        return job

    def find(self, name: str) -> Job | None:
        return self._by_name.get(name)

    def __iter__(self) -> Iterator[Job]:
        return iter(self._by_name.values())
