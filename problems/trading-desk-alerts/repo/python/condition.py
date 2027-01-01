from abc import ABC, abstractmethod


class Condition(ABC):
    """Something that is true, false or unknown at the moment."""

    @abstractmethod
    def value(self) -> bool | None:
        """None means unknown."""
