from dataclasses import dataclass


@dataclass(frozen=True)
class Bar:
    """What one symbol traded between two moments."""

    start: int
    end: int
    first: int
    high: int
    low: int
    last: int
    volume: int
