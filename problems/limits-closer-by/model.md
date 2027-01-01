## Short answer

"Not as it stands. A minute is a long time after risk has cut a client off. I would ask the risk team what delay they accept. If it is a second or so, I would send changes to the servers as they happen, and keep a time limit for the case where a message is lost. I would also ask why one small read takes 5 ms."

## What it buys

Suppose 19 of 20 reads come from memory in almost no time, and the rest still take 5 ms. The average read falls to about 0.25 ms, and the database sees a twentieth of these reads. But **the slowest 5 in 100 reads are as slow as before**, unless a quieter database answers them faster. The slowest complete orders have to be measured: they may be slow for another reason.

## What it breaks

- An old limit can be used for about a minute. That holds only if the minute starts with the read. If each use starts it again, a busy client's limit may never expire. The six servers learn of a change at different times, so the same order may pass on one and fail on another.
- A restarted server starts empty. Its first orders can send a burst of reads to the database, above all if several servers restart together.
- The **limit** rarely changes. The **amount already used** changes with each order. Keeping that in memory on six servers would be a far more serious matter.

## The case for it

Many firms can live with a short delay, for example when limits change only overnight. Then 20 lines are a bargain. Pushing each change to the servers is more to build, and messages can be lost.

## Example

Risk sets a client to zero at 10:00:00. One server read the limit at 09:59:58 and can accept that client's orders until 10:00:58.

## Sounds right, is false

- **"If the cache fails, we are just slower."** If the database has been sized for a twentieth of the reads, losing the cache can send it up to 20 times as many. It may fail too.
- **"We delete the entry whenever the limit changes, so it is never old."** A server can read the old limit, be overtaken by the change and the deletion, and then store the old value. A time limit bounds how long it stays.

## Fact and judgement

The average follows from the numbers assumed here, and the race is a fact. How old a limit may be is a judgement, and it belongs to the people who carry the risk.
