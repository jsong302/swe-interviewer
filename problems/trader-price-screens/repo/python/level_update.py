"""The message that an exchange sends when the size at one price has changed."""

from dataclasses import dataclass
from enum import Enum


class Side(Enum):
    BID = "BID"
    ASK = "ASK"


@dataclass(frozen=True)
class LevelUpdate:
    number: int
    side: Side
    price: int
    size: int  # the new total at this price, 0 when nothing is left
