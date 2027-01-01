# Model answer

## Short answer

To the manager: "Think of 64 cooks in a kitchen with one oven. More cooks do not make the oven faster, and they get in each other's way. I don't know yet what our oven is. Today I will run the report with four threads on the new machine. That helps to separate the two things that we changed."

## Why

**Two things changed.** Both may matter. Run the same day's data a few times with four and with 64 threads on the new machine, and compare with the 40 minutes. Each core there may be slower, or the database further away. Today's data may also simply be larger.

**Then look at the cores.**

- *Mostly idle:* threads are waiting for the database, the disk or a lock, or only a few have work. Look at what they wait for. A few snapshots of all threads often show it. The database may be slower because 64 queries now fight over it.
- *All busy:* 64 threads may need more memory than four, and in Java the clean-up may be taking the time. Or threads fight over the same piece of memory, or spin while they wait. Busy is not the same as useful.

**A ceiling.** If a tenth of the work must be done in order, no number of threads makes it more than ten times faster. That explains a limit, not a slowdown. For a slowdown, something must have been added: waiting for each other, starting threads, joining results, or slower cores.

**Then fix the cause.** Perhaps fewer threads for the database and more for the sums. Or do less: one query for all clients, and not one for each.

## The case against a long search

Trying 8, 16 and 32 threads takes an evening and may be enough. If 30 minutes is fine, stop there. The best number will move when data or machine change, so write down why it was chosen. That is judgement.

## An example

Every thread writes a line to one shared log for each trade. With four threads nobody notices. With 64 they mostly wait for the log. Writing in batches cures it.

## Sounds right, but false

- "Use one thread for each core." That is a start for pure calculation. For work that mostly waits, more can be right, up to what the other side can take.
- "Threads never help in Python." In a usual CPython process, one thread at a time runs Python code, but threads that wait for a network or disk do overlap. Some libraries also calculate outside that lock, and there are builds without it.
