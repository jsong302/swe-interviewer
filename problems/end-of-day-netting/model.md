## Read first

Follow one trade through three events: it is booked, it gets a new price, and the day ends. Everything goes to the open day as a difference: take back what counted, book what counts now. That keeps ended days unchanged without special code.

## Task 1

**One or two cents.** A trade was taken back by booking it with a negative size. Shares and value turn round correctly, but the fee does not. It rounds up, and rounding up a negative number moves it towards zero. For 150 dollars the fee is 2 cents, and less than 2 came back. Book with a sign instead: work out the fee of the real trade, then multiply everything by plus or minus one. A fee on the *difference* in value looks tidy and is wrong too, because two rounded fees are not the rounded fee of the sum.

**The trade that came back.** After a cancel the store forgot the trade, so a repeated message looked like a new one. Keep the trade and mark it as cancelled. The same must happen when the cancel arrives first. That second path is easy to miss, because the kept change is used up when the trade arrives.

## Task 2

A trade now counts, is on hold, or is cancelled. The clean solution is one method that gets the old and the new form of the trade: take back the old one if it counted, book the new one if it counts. Then `amend`, `cancel`, `hold` and `release` only decide what the new form is, and no case needs its own booking.

An assistant that sees only the entry file tends to add a set of held ids and an extra booking in each method. Check those proposals with an amendment on hold, and with a cancel on hold, which must not take the trade back twice.

## Task 3

Two costs hide here. Every question adds up all bookings of the day, and `mostOwing` does that for each member. Keep totals by member and symbol first. That is not enough, because sorting 10,000 members for each question is still too slow. Each trade moves only two members, so keep the ranking in order: a `TreeSet`, a `std::set`, or in Python a sorted list with `bisect`.

Traps: remove the old entry of a member *before* its cash changes, order by cash and name so that equal debts do not replace each other, leave out totals that came back to zero, and start each day with new tables rather than clearing shared ones.

**Cost.** A message is O(log m) for m members, `cash` is O(1), and `mostOwing` costs what it returns.

## Out loud

A strong candidate says "a correction is the difference between two states" and checks every change against it. They offer a nightly check: shares add up to zero over all members, and cash adds up to minus the fees.
