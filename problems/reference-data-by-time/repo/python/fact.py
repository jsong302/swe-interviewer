from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Fact:
    """What the vendor says a field is from a moment on. A value of None means no value of its own."""

    time: int
    value: str | None
    revision: int
