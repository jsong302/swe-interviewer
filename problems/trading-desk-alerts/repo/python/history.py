class History:
    """The names of the alerts that have fired, in order."""

    def __init__(self) -> None:
        self._names: list[str] = []

    def add(self, name: str) -> None:
        self._names.append(name)

    def since(self, count: int) -> list[str]:
        """Everything after the first `count` names."""
        return self._names[count:]
