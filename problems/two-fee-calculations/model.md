## Short answer

"First I ask about the tenth that differs. If both must always agree on the exchange's fee, that part should exist once. But an invoice and an internal report answer to different people. I would share the fee table and the basic sum, and keep two short functions on top. I would not merge with two switches."

## Reasons

The useful question is not how similar the text is. It is **whether a change to one must always be a change to the other**. If both use the exchange's rate, two copies mean that one may be forgotten. A client's discount changes the invoice. Whether it changes the report depends on what the report measures, so I would ask.

Two true-or-false parameters allow four combinations. Probably only two are used, and the other two may not be tested. At the call, `fee(trade, true, false)` tells a reader very little. Each new difference tends to add another switch.

## The case against

Keeping two copies has its own cost. A fix is made in one and missed in the other, and the firm invoices one number and reports another. If nobody can explain the differences, they may simply be faults, and merging brings them to light. With named options instead of bare `true` and `false`, and a test for each, one function can be a good answer.

## Example

Sales agrees that one client pays no fee on small trades. Someone adds that to the merged function. The profit report used the same function for what the exchange charges us. It now shows no cost for those trades, although we still pay. The tests for the invoice still pass.

## Sounds right, is false

- **"Duplicated code is always worse than shared code."** Undoing a wrong merge can cost more than keeping two copies, because every caller now depends on it.
- **"The tests pass, so the merge changes nothing."** They show only that the tested cases agree. Running a month of real trades through the old and the new version says much more.

## Fact and judgement

The four combinations are a fact. How much similarity justifies a merge is judgement. So is any rule about the third copy: it is a useful reminder, not a reason.
