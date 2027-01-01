from __future__ import annotations

from typing import TYPE_CHECKING

from form import Form

if TYPE_CHECKING:
    from alert import Alert


class Condition:
    """A condition with its latest value, and everything that depends on it."""

    def __init__(self, number: int, form: Form) -> None:
        self.number = number  # in the order added
        self.form = form
        self.value = form.value()
        self.used_by: dict[Condition, int] = {}  # and how many times each of them names it
        self.alerts: list[Alert] = []
        form.attach(self)

    def replace(self, form: Form) -> None:
        """Takes another form. The value is still that of the old one."""
        self.form.detach(self)
        self.form = form
        form.attach(self)
