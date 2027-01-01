# Model answer

## Short answer

First ask what happened to step three. If we do not know whether the euros left, find out before anything else. If they did not because the other bank was down, try again, for hours if needed. If the bank refused for good, for example because the account is closed, ask the client: another account, or the money back? A person gets every case that is still open after a fixed time, and large amounts sooner.

## Why

**No database can undo all of this.** The first two services have committed their parts, and the third may have. The transfer needs its own record: its number, the steps done, the current one, the last error. After a crash, the system goes on from there. Each step must be safe to repeat under the same number.

**Forward or back.** With two of three steps done, I would rather finish. That is judgement. Going back is a new action, not an eraser. If we sell the euros again, today's price may differ. Decide beforehand who bears the difference, and what the client's statement shows.

**Unknown is not failed.** If the answer got lost and we give the dollars back, the client may have the money twice.

**Order matters.** Check what can be checked, such as the account number, before the first step. Put the step that cannot be taken back last. Here that is already so.

**What the client sees.** "Being sent, expected by noon", and not a wrong balance.

## The case against

Some databases can prepare a commit together and then all commit. Everybody holds locks until the decision arrives. If the coordinator dies at the wrong moment, they wait. A bank abroad will not take part anyway. Inside one firm, with few and short steps, it can be a fair choice. Simpler still, two of the services could share one database. That is judgement.

## An example

A job repeats the third step every minute, for ever. One account number is wrong. Nobody looks, because nothing has "failed". A rule such as "older than two hours goes on a person's list" would have found it the same day.

## Sounds right, but false

- "Taking a step back is the same as a rollback." Others may have seen the step already, and prices may have moved.
- "We repeat until it works, so we need no people." Some refusals pass, such as a limit for the day. A closed account does not.
