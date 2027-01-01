# Model answer

## Short answer

My colleague is right about the first rule and wrong about the second. "Every order has a client" holds for every program, and is unlikely to change. The database can guarantee it: the column is `NOT NULL`, with a foreign key to the clients. The approval rule depends on time, amount and people, and it changes. It belongs in one well-tested place in the program.

My test: would the data make no sense if this were broken? Then the database should refuse it. Is it a policy about how we work? Then the program decides.

## Why

**Programs are not the only writers.** There are repair scripts, imports, a second service, and somebody at two in the morning. Only the database sees them all.

**Two requests at once.** A program looks whether the client exists, then inserts the order. In between, the client can be deleted. The same gap lets two requests both find a name free and both take it. A foreign key or a unique constraint closes the gap. A foreign key alone still lets an order through that names no client, hence the `NOT NULL`.

**What the database does badly.** A PostgreSQL `CHECK` constraint may look only at its own row, so "the client's total stays below the limit" cannot be written as one. Triggers can do more, but they are easy to overlook. I also find them harder to test and to change. That is judgement.

**Errors.** The program should check too, where that gives the user a clear message. Then the constraint is the last line, not the first.

## The case against

Constraints cost something at each write, and they make imports and repairs stricter. In PostgreSQL, a foreign key does not create an index on the column that refers to the client, so deleting a client can be slow. If the data is split over several databases, a foreign key cannot reach across. A team with one service and strict access can keep more rules in the program, and live well.

## An example

An import runs twice and every trade is stored twice. The program checks for doubles, but the import does not go through the program. A unique constraint on the trade's number would have refused the second run.

## Sounds right, but false

- "We check first, so the constraint adds nothing." Not with two requests at once.
- "A rule in both places is always safer." Two copies of a changing policy drift apart.
