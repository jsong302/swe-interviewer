from strategy import Strategy


class Journal:
    """Every command sent to the machines, oldest first."""

    def __init__(self) -> None:
        self._entries: list[str] = []

    def started(self, strategy: Strategy, now: int) -> None:
        self._entries.append(f"{now} START {strategy.name}")

    def stopped(self, strategy: Strategy, now: int) -> None:
        self._entries.append(f"{now} STOP {strategy.name}")

    def since(self, count: int) -> list[str]:
        return self._entries[count:]
