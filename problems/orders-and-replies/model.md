# Model answer

## The bug

The program does not store the size that a request asks for. It stores the difference from the size that the order would have if all earlier requests were confirmed. When an earlier request is refused, that starting point never comes true, but the differences built on it stay.

Take an order of 100. We ask for 150, which is stored as +50, and then for 120, stored as -30. If both are confirmed, the size is 120. If the first is refused, the exchange has 120 and we have 70. Later confirmed changes carry the error on, because they are differences too. So it usually stays until the order is done.

This explains the report. Fills were never the problem: they change what has traded and not the size. Several changes are fine as long as all are confirmed, or as long as only the last one is refused and no other change follows it.

## The fix

Store the size that was asked for, and set it when the request is confirmed. `asked` is then not needed. A confirmed size is then right whatever happened before.

## Traps

- **Only taking the refused difference out of `asked`.** This repairs requests made after the refusal. A request that was already on its way still holds a difference from the wrong start. The visible example passes, but the fault is still there.
- **Taking the difference from the confirmed size.** This breaks a case that worked: two changes that are both confirmed.
- **Storing the open quantity at the moment of asking.** Trades that arrive before the answer are then lost.

It is also correct to add a refused difference to the next waiting change, or to take it out of `asked` if no change waits. That is harder to read.

A strong candidate says: "We hold a guess about the future as if it were a fact. Which answers make the guess wrong?"

## The review

Follow one order in each status through `stop`.

- **Open:** it gets a cancel, unless an order before it raised an error. Then the loop is over, and the order that failed is marked as if its cancel had been sent.
- **Sent:** it is skipped, and nobody comes back to it when it is accepted.
- **Being cancelled:** it can still trade, but the screen already says `STOPPED`, or still shows the old text if a cancel failed.

Then look for other ways out. `place` is closed and `change` is not. Last, count the messages: 3,000 cancels at once against a limit of 100 in a second.

One design answers nearly all of this. `stop` sets a flag. A timer then sends a few cancels each time for orders that are open and not yet being cancelled, and marks each one only after it was sent. Later runs pick up failed and late orders. The screen is worked out from the orders that are left.
