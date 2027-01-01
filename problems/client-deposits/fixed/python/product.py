from dataclasses import dataclass


@dataclass(frozen=True, eq=False)
class Product:
    """What contracts on the same goods have in common."""

    rate: int  # for a lot on its own
    spread: int  # for a bought and a sold lot together

    def need(self, bought: int, sold: int) -> int:
        return min(bought, sold) * self.spread + abs(bought - sold) * self.rate
