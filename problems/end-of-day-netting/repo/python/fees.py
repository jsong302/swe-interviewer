"""What the clearing house charges."""

VALUE_PER_CENT = 100_00  # one cent for every 100 dollars


def fee(value: int) -> int:
    """The fee that each side pays for a trade of this value. A part of 100 dollars costs a full cent."""
    return -(-value // VALUE_PER_CENT)
