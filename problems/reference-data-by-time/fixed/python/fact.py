from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Fact:
    """What the vendor says a field is from a moment on. A value of None means no value of its own.

    `version` is the version of the catalog that this message made. A withdrawal is kept as a record too:
    its revision still has to turn away older messages."""

    time: int
    value: str | None
    revision: int
    version: int
    withdrawn: bool = False
