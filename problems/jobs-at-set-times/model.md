## Questions worth asking

How late may each kind be? May a job run twice? What happens to missed runs, overlaps and clock changes? The answers show that the average load is small, that one second of the day is very large, and that the three kinds need three different promises.

## Numbers

- 100 million runs a day is 1,157 a second. At 09:00:00, 1.2 million are due at once.
- With the ordinary load on top, reminders must leave at 61,500 a second. The notification service accepts 100,000.
- Calls start at about 9,500 a second, so about 4,750 are open at a time. They only wait, so a few machines are enough.
- Reports need 867 cores for half an hour. I put 500 in each data centre, so 1,000 are left when one is lost.
- Each run changes a row when it starts and when it ends: 142,000 rows a second. In batches of 100 that needs just over seven database groups. One at a time, it would need 48.

I would take 12 database groups. With ordinary planning included, they are about 60% busy at the worst moment.

## Design

**Two tables.** A *schedule* holds the customer's rule, the time zone name and the next moment to run. A *run* is one planned execution. Its key is the schedule id, the schedule's version and the planned time. Both are placed by a hash of the schedule id, so they share a group and can change in one transaction, and 09:00 is spread over all 12.

**Planning.** The data is cut into 240 parts. Each part has one owner process, which holds a 30-second lease that it keeps renewing. Every 10 seconds it finds schedules due in the next two minutes. In one transaction it locks the schedule, checks that its version and next time are still what it read, inserts the run and moves the schedule to its next time. So neither a second owner nor an old reading can add a wrong run. The owner spreads this work evenly: the 1.2 million runs for 09:00 cost 20,000 row changes a second during the two minutes before.

**Starting.** The owner holds the coming runs in memory and offers each one, at its time, to senders for that kind of job. A sender with room claims up to 100 in one transaction: change "planned" to "started", only where it is still "planned" and the database's own clock is at least 50 ms past the planned time. Only what was changed may be sent. This settles races between machines, and a fast clock elsewhere cannot start a run early.

**Cancelling.** One transaction locks the schedule, gives it a new version and marks its planned runs as cancelled. A new time is handled the same way. The claim then finds nothing to change, whatever is in memory.

**Customers.** All calls for one customer go to one sender, chosen by hash, which allows 500 open calls for each customer. The largest needs 250 to finish in 60 seconds. If its server hangs, its calls would use as much waiting time as 600,000 healthy ones. With the limit, only that customer is late. Senders live in a network that cannot reach our internal systems, because customers choose the addresses.

**Time zones.** Keep "09:00, Berlin" and compute one next moment at a time, using the rules we were given for skipped and repeated hours. The next moment must be later than the last one, so several skipped times become one run. When a country changes its clock rules, recompute the next moment for schedules in that zone.

## What breaks

- **An owner dies.** Its lease ends within 30 seconds, and another reads the planned runs from the database. Runs offered to a dead sender but never claimed are offered again.
- **A sender dies after claiming.** A claim expires after 30 seconds unless it is renewed. We do not know whether the call went out. No answer for 10 seconds is the same case. Customers who accept repeats get the same run id again. For the others, we record "unknown" and tell them.
- **The sender was only paused.** Each claim has a new attempt number. Renewing a claim, recording a result and publishing a report work only with the current number, so an old sender changes nothing. It checks its claim before each call. But a call already on its way can still arrive, late and even beside the next run. Only the customer's server can recognise it, by its id.
- **Clear failures.** A refused connection is tried again, a few times, with growing and slightly random waits.
- **A database server dies.** A majority chooses another within 30 seconds, and the old one can no longer confirm anything. This relies on two copies confirming every change. If one is enough, which is a setting in many databases, a takeover can forget a claim and run a job twice, or lose a new schedule.
- **We were down for an hour.** One-time jobs run late if still useful. A repeating job gets its latest missed run only. New work goes first, and the backlog uses what is left.
- **A run is still busy.** A unique index allows one "started" run for each schedule. If the claim finds one, however old, it records the new run as "skipped".

## Alternatives rejected

- **Split by due time.** Finding due jobs is easy, but one group gets all of 09:00.
- **A queue with delayed messages.** Some products limit the delay to minutes or days, and changing a waiting message is often impossible. The schedule table would still be needed.
- **Timers in memory only.** Exact, but a restart forgets them.
- **Spread 09:00 over several minutes.** Right for reports. It breaks the promise for reminders.

The price of this design is several row changes for every run. That buys a history, safe cancels and recovery from one place.
