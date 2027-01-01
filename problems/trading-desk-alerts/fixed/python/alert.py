from condition import Condition


class Alert:
    """Fires when one condition comes true, and again only after another one has armed it."""

    def __init__(self, name: str, number: int, when: Condition, again: Condition) -> None:
        self.name = name
        self.number = number  # in the order added
        self._when = when
        self._again = again
        self.armed = when.value is not True
        when.alerts.append(self)
        again.alerts.append(self)

    def look(self) -> bool:
        """Brings the alert up to date, and returns whether it fires now."""
        if self._when.value:
            fires = self.armed
            self.armed = False
            return fires
        if self._again.value:
            self.armed = True
        return False
