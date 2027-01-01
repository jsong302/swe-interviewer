class Clock:
    """Counts the events of the night, so that two of them never have the same time."""

    def __init__(self) -> None:
        self._now = 0

    def tick(self) -> int:
        self._now += 1
        return self._now
