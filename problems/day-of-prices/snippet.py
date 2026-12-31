import numpy as np


def tidy(prices, start, end):
    """The prices from start to end, with bad (negative) ones set to zero."""
    part = prices[start:end]
    part[part < 0] = 0
    return part


def above(prices, level):
    """How far each price above the level is above it."""
    chosen = prices[prices > level]
    chosen -= level
    return chosen


def traded_value(prices, quantities):
    """The value of all trades together."""
    return np.sum(prices * quantities)
