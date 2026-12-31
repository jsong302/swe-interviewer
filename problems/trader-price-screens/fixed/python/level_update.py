"""The messages that an exchange sends on a channel."""

from dataclasses import dataclass
from enum import Enum


class Side(Enum):
    BID = "BID"
    ASK = "ASK"


@dataclass(frozen=True)
class LevelUpdate:
    """The size at one price has changed."""

    number: int
    side: Side
    price: int
    size: int  # the new total at this price, 0 when nothing is left


@dataclass(frozen=True)
class Clear:
    """Every order of the channel is gone."""

    number: int
