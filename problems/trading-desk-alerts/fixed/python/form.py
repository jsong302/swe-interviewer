from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from condition import Condition


class Form(ABC):
    """What a condition says. It can be replaced while others keep using the condition."""

    @abstractmethod
    def value(self) -> bool | None:
        """None means unknown."""

    @abstractmethod
    def attach(self, owner: Condition) -> None:
        """From now on the owner hears about changes."""

    @abstractmethod
    def detach(self, owner: Condition) -> None: ...

    def part_changed(self, before: bool | None, now: bool | None, times: int) -> None:
        """A condition that this one names so many times has another value."""
