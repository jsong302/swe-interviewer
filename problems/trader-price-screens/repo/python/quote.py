"""What a screen shows for one symbol."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Quote:
    symbol: str
    sure: bool
    bid: tuple[int, int] | None = None  # price, size
    ask: tuple[int, int] | None = None

    def __str__(self) -> str:
        if not self.sure:
            return f"{self.symbol} UNSURE"
        return f"{self.symbol} {_side(self.bid)} {_side(self.ask)}"


def _side(level: tuple[int, int] | None) -> str:
    return "-" if level is None else f"{level[1]}@{level[0]}"
