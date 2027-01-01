# Model answer

**Understand first.** An order has a past and a future. What it has traded, and the fee for it, is fixed. What is left
and its limit decide what comes next.

**Bug 1, in `order`.** `isOpen` compares the arrival with the end of the bar. An order sent in the middle of a bar then
trades at the first price of that bar, a price from before it was sent. The fix is to compare with the start, as the
check for the cancel already does.

**Bug 2, in `fees`.** The minimum belongs to the whole order, but it is charged for every piece. Work out the fee for
all shares traded so far, and add only the difference to what was charged before. Taking the minimum on the first piece
and the plain rate after that charges too much when the first piece is small.

**Split.** What is left is multiplied, and what has traded is not. So the new quantity is `traded + left * ratio`.
Multiplying the whole quantity leaves too much to trade. Orders on their way are included. The value of the shares stays
exactly the same. A price rounded to whole cents after the split would show a profit or a loss that nobody made, and
perhaps a false deepest fall. It is simple to keep the value from the last bar, and to change only the number of shares.

**Speed.** One bar costs too much in three places.

- `book` looks at every order ever sent for the symbol, and sorts the open ones. Keep the orders on their way in a
  queue, because with a fixed delay the first sent is the first to arrive. Once in, they wait in a heap or a sorted set
  for each side, best first. A bar looks at the front until the price or the volume stops it. Finished and cancelled
  orders are dropped there.
- `account` adds up all symbols after every bar. Only one of them changed, so keep the sum and adjust it.
- `history` goes through all totals for each `result`. The highest total and the deepest fall so far are enough.

A bar then costs about `log n` for each order that arrives or leaves, whatever the number of waiting orders. A split
visits all orders that its symbol still keeps in these structures, but splits are rare.

Three shortcuts break rules. An order that goes straight to its side can trade before it arrives. A cancel that removes
the order at once is too early, because a bar may still start before the cancel arrives. And a split can make two limits
equal by rounding. Then the lower number goes first, so the prepared order has to be built again.

**Said out loud.** "It multiplies the quantity. What if forty shares have traded already?" "Let me run the old and the
new version on random calls, with small prices, so that rounding happens often."
