from dataclasses import dataclass

from side import Side


@dataclass(frozen=True, eq=False)
class Order:
    """An order as the trader gave it."""

    id: str
    side: Side
    quantity: int
    limit: int
