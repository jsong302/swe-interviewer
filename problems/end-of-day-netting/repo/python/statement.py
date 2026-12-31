"""The daily statement that a member receives."""

from day_ledger import DayLedger


def statement_lines(ledger: DayLedger, member: str) -> list[str]:
    lines = [(symbol, ledger.shares(member, symbol)) for symbol in ledger.symbols(member)]
    lines.append(("CASH", ledger.cash(member)))
    return [f"{name} {amount}" for name, amount in lines if amount != 0]
