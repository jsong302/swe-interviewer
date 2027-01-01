# Model answer

## Short answer

Each transaction decided on a total that the other was about to change. At the usual settings, neither could see the other's order, because it was not committed yet. They inserted two different rows, so there was no clash to report. I would make both pass through one shared row for the client, so that the second has to wait and then sees the truth.

## Why

A transaction promises all or nothing. How much it is shielded from others depends on the isolation level. PostgreSQL uses Read Committed unless told otherwise, and MySQL's InnoDB uses Repeatable Read. Both allow this result.

Three preventions:

- **Lock the client's row** with `SELECT ... FOR UPDATE` before adding up. Use Read Committed, so that the sum is read fresh after the wait. This works only if every path that adds an order does it.
- **Keep the total in the client's row**, and change it with one statement that adds the amount only if the result stays within the limit. The check and the change become one step. The total can drift, so compare it with the orders regularly.
- **Use Serializable.** In PostgreSQL one of the two fails with error `40001`, and the program must run it again from the start. All transactions that matter here must use this level.

Locking the orders that were found is not enough in PostgreSQL. The dangerous order is the one that does not exist yet.

## The case against

With the shared row, orders of one client wait for each other. For most clients nobody notices. For a very busy one, it sets the top speed. Do not call another service while holding the lock. With Serializable in PostgreSQL they need not wait, but work is thrown away and repeated. Judgement: I prefer the shared row, because a reader can see it in the code. Others prefer Serializable, because nobody can forget a lock.

## An example

Two servers are running, and one must always stay up. Two engineers each take a different one out for repair at the same moment. Each check sees the other server running, so both are allowed. It is the same fault, without money.

## Sounds right, but false

- "It is in a transaction, so nobody can interfere." Not at the usual levels.
- "Isolation levels mean the same in every database." The names are shared. The behaviour is not.
