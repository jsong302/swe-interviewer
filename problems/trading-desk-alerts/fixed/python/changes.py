from collections.abc import Iterable
from heapq import heapify, heappop, heappush

from alert import Alert
from condition import Condition


def carry_on(start: Iterable[Condition]) -> list[Alert]:
    """Updates these conditions and all that depend on them. Returns the alerts to look at, in the order added.

    A condition uses only earlier ones. Taken in the order added, each is worked out once, after all its parts."""
    waiting = {condition.number: condition for condition in start}
    numbers = list(waiting)
    heapify(numbers)
    alerts: set[Alert] = set()
    while numbers:
        condition = waiting.pop(heappop(numbers))
        before, now = condition.value, condition.form.value()
        if now is before:
            continue
        condition.value = now
        if condition.alerts:
            alerts.update(condition.alerts)
        for user, times in condition.used_by.items():
            user.form.part_changed(before, now, times)
            if user.number not in waiting:
                waiting[user.number] = user
                heappush(numbers, user.number)
    return sorted(alerts, key=lambda alert: alert.number)
