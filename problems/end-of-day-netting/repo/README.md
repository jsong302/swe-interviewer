# End-of-day netting

Members of a clearing house trade with each other on an exchange. They do not exchange shares and cash for every single
trade. The clearing house adds everything up, and at the end of the day each member receives or pays one amount of cash
and one number of shares for each symbol. This is called netting. This program follows the trades and does the sums.
Everything is kept in memory.

Prices, fees and cash are whole cents, and sizes are whole shares. Shares and cash above zero are what a member receives,
and below zero what it has to deliver or pay. The buyer of a trade receives the shares and pays size times price, the
seller the other way round.

## Files

| File | What it does |
|---|---|
| SettlementDesk | The entry point. Messages from the exchange, the end of the day, and questions |
| Trade | One trade, as of its latest version |
| TradeStore | The trades by id |
| EarlyChanges | Changes that arrived before the trade they belong to |
| Fees | What the clearing house charges |
| DayLedger | What was booked on one day |
| Statement | The daily statement that a member receives |

Methods of `SettlementDesk` are in camelCase in every language, because other programs call them by name.

## Using it

- `trade(id, buyer, seller, symbol, qty, price)` is a new trade, which is version 1. Size and price are above zero. A
  member may be on both sides.
- `amend(id, version, qty, price)` gives a new version of a trade, with another size or price. `cancel(id, version)`
  says that the trade never should have been made. Versions of changes are 2 or higher, and each change of a trade has a
  higher version than those made before it.
- These three return true if the message took effect at once, and false if it was ignored or kept for later. A new
  version takes effect even if its size and price are the same as before. A trade that arrives after its own cancel is
  ignored.
- `closeDay()` ends the open day, starts the next one, and returns the number of the day that ended. The first day is 1.
- `shares(member, symbol)` and `cash(member)` return the net amounts booked on the open day so far, 0 if there is
  nothing. `mostOwing(count)` returns the members whose cash on the open day is below zero, the largest debt first and
  equal debts from A to Z, at most `count` of them. `count` is at least 1.
- `statement(day, member)` returns the statement for a day that has ended, or for the open day as it stands now.

## Rules

1. **A trade counts once, in its latest version.** The exchange may send any message again, exactly as it was. Messages
   may also overtake each other. A change with a lower version than one that already took effect is ignored. A change
   that arrives before its trade is kept, and takes effect when the trade arrives.
2. **A cancel is final.** It is always the last change that the exchange makes to a trade. Once it has arrived, the trade
   does not count and never will, whatever else arrives before or after it.
3. **A day that has ended never changes.** Members have received their statements and have paid. Whatever happens later to
   a trade of an earlier day is booked on the open day, as the difference between what counted before and what counts now.
4. **The fee belongs to the trade.** Each side of a trade pays a fee of one cent for every 100 dollars of its value, and
   a part of 100 dollars costs a full cent. Members pay the fee for the latest version only, and only if the trade
   counts. For everything else they get back exactly what they were charged. Fees are part of the cash.
5. **A statement shows what moves.** It has one line for each symbol, from A to Z, such as `ACME -300`, and then the
   line for the cash, such as `CASH 29700`. A line whose amount is zero is left out.
