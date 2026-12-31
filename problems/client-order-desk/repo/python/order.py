"""One client order, from the moment we accept it until nothing more can happen to it."""

from dataclasses import dataclass
from enum import Enum


class Side(Enum):
    BUY = "BUY"
    SELL = "SELL"

    @property
    def sign(self) -> int:
        return 1 if self is Side.BUY else -1


class State(Enum):
    WORKING = "working"  # at the exchange
    CANCELLING = "cancelling"  # we asked for a cancel, no answer yet
    DONE = "done"  # completely filled, or cancelled


@dataclass
class Order:
    id: str
    client: str
    symbol: str
    side: Side
    qty: int
    filled: int = 0
    state: State = State.WORKING

    @property
    def open(self) -> int:
        """Shares that are not filled yet."""
        return self.qty - self.filled

    def fill(self, qty: int) -> None:
        self.filled += qty
        if self.open == 0:
            self.state = State.DONE
