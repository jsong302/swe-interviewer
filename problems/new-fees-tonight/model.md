## Short answer

Going back replaces the code. It does not replace the fees that were stored, or the bills built from them. So I would first let the new code run beside the old one on real trades, compare the results, and bill from the old one. When every difference is explained, I switch over a few clients, then the rest. A switch in the settings lets us return quickly. We also prepare the correction of stored fees before we need it.

## Reasons

- **Fact:** a release can be undone only as far as its effects can. Stored data, sent messages and deleted columns do not come back just because the old program does.
- **Fact:** to return at once to the old code on the same database, the data that it needs must still be there and usable. So when a column is replaced, keep the old one filled as well, fill the new one for existing rows, and remove the old one only when nothing reads it any more.
- **Judgement:** fees suit a comparison, because old and new can both be calculated from the same trade without any effect on the client.
- **Judgement:** choose the first clients so that they cover the awkward cases. The ten smallest may have only simple fees.

## The case against

Running both costs work: two versions to keep right, a comparison to build, and differences that turn out to be old mistakes. Every switch adds a state to think about, and ten independent switches already allow 1,024 combinations. If a day's fees can be calculated again with one command before anybody is billed, your colleague's plan is reasonable. So is releasing at once when two versions side by side would contradict each other, for instance when a new law applies to all clients from one date.

## An example

The comparison runs for three days. Of 200,000 trades, 140 differ. Of these, 130 were rounded wrongly by the old code, and 10 show a fault in the new one, for trades cancelled on the same day. No client got one of the 10 new faults. We check which bills the 130 old ones reached. The switch and the old code have an owner and a removal date.

## What sounds right and is false

- "We can always go back." The old code may run again, but that does not correct bills that were sent. And if the stored data has changed too much, the old code may not work at all.
- "It passed all the tests, so a slow start is a waste." The tests contain the cases that we thought of. Real trades may contain others.
