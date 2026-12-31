# stage: 1
# Looks through all broker trades with the same terms from the start each time.
from collections import defaultdict
from typing import NamedTuple


class Trade(NamedTuple):
    id: str
    time: int  # ms since midnight
    terms: tuple  # symbol, side, quantity and price: all that must be equal


def reconcile(ours, broker, tolerance):
    our_trades = read_ours(ours)
    broker_trades = [read_broker_line(line) for line in broker]

    waiting = defaultdict(list)  # terms -> broker trades not yet taken, earliest first
    for trade in sorted(broker_trades, key=lambda t: t.time):
        waiting[trade.terms].append(trade)

    our_matched, broker_matched = set(), set()
    for trade in sorted(our_trades, key=lambda t: t.time):
        candidates = waiting[trade.terms]
        for i, other in enumerate(candidates):
            if other and trade.time - tolerance <= other.time <= trade.time + tolerance:
                our_matched.add(trade.id)
                broker_matched.add(other.id)
                candidates[i] = None
                break

    missing = [f"MISSING {t.id}" for t in our_trades if t.id not in our_matched]
    extra = [f"EXTRA {t.id}" for t in broker_trades if t.id not in broker_matched]
    return missing + extra


def read_ours(lines):
    trades = {}
    for line in lines:
        kind, trade_id, *rest = line.split(" ")
        if kind == "CANCEL":
            del trades[trade_id]
        else:
            time, side, quantity, symbol, price = rest
            trades[trade_id] = Trade(trade_id, clock_ms(time), (symbol, side[0], int(quantity), price_units(price)))
    return list(trades.values())


def read_broker_line(line):
    trade_id, time, symbol, side, quantity, price = line.split(",")
    return Trade(trade_id, int(time), (symbol, side, int(quantity), price_units(price)))


def clock_ms(text):
    hours, minutes, seconds = text.split(":")
    return (int(hours) * 60 + int(minutes)) * 60_000 + int(seconds.replace(".", ""))


def price_units(text):
    """The price in ten-thousandths, so that 101.5 and 101.5000 are equal."""
    whole, _, decimals = text.partition(".")
    return int(whole + decimals.ljust(4, "0"))
