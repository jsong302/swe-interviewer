from collections.abc import Iterable

from alert import Alert
from changes import carry_on
from condition import Condition
from history import History
from market import Market, What
from reader import Reader


class AlertDesk:
    """Follows one trading desk and records the alerts that fire."""

    def __init__(self) -> None:
        self._market = Market()
        self._conditions: dict[str, Condition] = {}
        self._reader = Reader(self._market, self._conditions)
        self._alerts: dict[str, Alert] = {}
        self._history = History()
        self._waiting: dict[Alert, None] = {}

    def addCondition(self, name: str, text: str) -> bool:
        number = len(self._conditions)
        form = self._reader.read(text, number)
        if name in self._conditions or form is None:
            return False
        self._conditions[name] = Condition(number, form)
        return True

    def change(self, condition: str, text: str) -> bool:
        found = self._conditions.get(condition)
        form = None if found is None else self._reader.read(text, found.number)
        if found is None or form is None:
            return False
        found.replace(form)
        self._look([found])
        return True

    def addAlert(self, name: str, when: str, again: str) -> bool:
        if name in self._alerts or when not in self._conditions or again not in self._conditions:
            return False
        self._alerts[name] = Alert(name, len(self._alerts), self._conditions[when], self._conditions[again])
        return True

    def price(self, symbol: str, price: int) -> None:
        self._look(self._market.set(What.PRICE, symbol, price))

    def noPrice(self, symbol: str) -> None:
        self._look(self._market.set(What.PRICE, symbol, None))

    def order(self, symbol: str, shares: int) -> None:
        self._look(self._market.add(What.OPEN, symbol, shares))

    def cancel(self, symbol: str, shares: int) -> None:
        self._look(self._market.add(What.OPEN, symbol, -shares))

    def fill(self, symbol: str, side: str, shares: int) -> None:
        changed = self._market.add(What.POSITION, symbol, shares if side == "buy" else -shares)
        self._look(changed + self._market.add(What.OPEN, symbol, -shares))

    def value(self, condition: str) -> bool | None:
        found = self._conditions.get(condition)
        return None if found is None else found.value

    def isArmed(self, alert: str) -> bool:
        self._catch_up()
        return alert in self._alerts and self._alerts[alert].armed

    def fired(self, since: int) -> list[str]:
        self._catch_up()
        return self._history.since(since)

    def _look(self, changed: Iterable[Condition]) -> None:
        """Ends a step that gave these conditions another value."""
        self._waiting.update(dict.fromkeys(carry_on(changed)))

    def _catch_up(self) -> None:
        for alert in sorted(self._waiting, key=lambda alert: alert.number):
            if alert.look():
                self._history.add(alert.name)
        self._waiting.clear()
