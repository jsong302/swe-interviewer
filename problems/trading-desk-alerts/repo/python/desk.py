from alert import Alert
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

    def addCondition(self, name: str, text: str) -> bool:
        condition = self._reader.read(text)
        if name in self._conditions or condition is None:
            return False
        self._conditions[name] = condition
        return True

    def addAlert(self, name: str, when: str, again: str) -> bool:
        if name in self._alerts or when not in self._conditions or again not in self._conditions:
            return False
        self._alerts[name] = Alert(name, self._conditions[when], self._conditions[again])
        return True

    def price(self, symbol: str, price: int) -> None:
        self._market.set(What.PRICE, symbol, price)
        self._look()

    def noPrice(self, symbol: str) -> None:
        self._market.forget(What.PRICE, symbol)
        self._look()

    def order(self, symbol: str, shares: int) -> None:
        self._add(What.OPEN, symbol, shares)

    def cancel(self, symbol: str, shares: int) -> None:
        self._add(What.OPEN, symbol, -shares)

    def fill(self, symbol: str, side: str, shares: int) -> None:
        self._add(What.POSITION, symbol, shares if side == "buy" else -shares)
        self._add(What.OPEN, symbol, -shares)

    def value(self, condition: str) -> bool | None:
        found = self._conditions.get(condition)
        return None if found is None else found.value()

    def isArmed(self, alert: str) -> bool:
        return alert in self._alerts and self._alerts[alert].armed

    def fired(self, since: int) -> list[str]:
        return self._history.since(since)

    def _add(self, what: What, symbol: str, shares: int) -> None:
        self._market.set(what, symbol, (self._market.number(what, symbol) or 0) + shares)
        self._look()

    def _look(self) -> None:
        for alert in self._alerts.values():
            if alert.look():
                self._history.add(alert.name)
