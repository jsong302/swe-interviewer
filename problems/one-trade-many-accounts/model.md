# Model answer

## The bug

After each piece some units are left over, because every share is rounded down. The program shares them again with the next piece. That forgets how much of them each account was owed.

Say three accounts want 98, 1 and 1 of every 100 units, traded in pieces of 50. The first piece gives 49 units to the large account and leaves one, of which each small account owns a half. The next piece shares 51 units: the large account gets another 49, and the small ones have 0.51 each, again nothing. Soon two units wait all the time and the large account gets all 50 of each piece. The small ones would need about 100 units at once to get one each, and that never happens.

This fits the report. Nothing is missing, because waiting units are counted. One piece is right, because nothing waited before it.

## The fix

Let each account keep its own remainder. `lost` already holds it, in parts of a unit, but it is replaced with every piece. Add it to the account's share of the new quantity instead: `lost + qty * want`.

Taking the share of everything traded so far and subtracting what was given is just as good. Both use whole numbers, and the products fit in 64 bits.

An account never has to give a unit back, because its share of a growing total only grows. Fewer units wait than there are accounts.

## Traps

- **Putting it right in `finish` only.** The final numbers are then correct, but accounts get their units late, and a large account may have to give some back.
- **Giving out the left-over units after each piece.** The same accounts win each time, and the rule says that they wait.
- **Adding the remainder and keeping the waiting units in the sum.** They then count twice.

A strong candidate asks: "how much of the waiting units is each account owed?"

## The review

The question for a job that may run again is: what if it stops after this line, and what does the next run do?

- **After the delete, or between two inserts:** readers see nothing or a part. Use one transaction for all of it. Worse, if the quantity is corrected to the sum of that part, the next run takes it for complete.
- **After the inserts, before the bank has answered:** the next run finds complete shares and returns. The check turns a failure that would repair itself into one that stays. Sending again does no harm, so leave it out.

Then ask whether a later run has the same input as the first. The sizes may have changed, so read those of the time of the trade. The order of the rows may have changed too, and it decides who gets the last unit. Sort by account. That line did not change, but it was right only while the job ran once.
