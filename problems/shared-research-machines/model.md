## Questions worth asking

What are people waiting for, and how long should it take? How big is one piece of work? Can days be replayed separately? Where does the data live? The complaints turn out to be about ordering and restarts, not about too few machines.

## Numbers

- One replayed day is 20 seconds. A quick test is 250 of them, or 1.4 core hours. A sweep is 50,000, or 278.
- A day asks for 8,708 core hours and the pool has 12,288. It is 71% used, so there is enough.
- By 18:00 the pool has done about 4,600 core hours. The remaining 4,100 take 8 hours, so sweeps finish at about 02:00.
- 512 cores with 20-second pieces free about 26 cores every second.
- If every piece fetched its 500 MB file, a full pool would need 12.8 GB/s. Central storage gives 5. This is the real bottleneck.

## Design

**Small pieces.** The platform splits a submission into pieces: one day, one group of settings. This is the main decision, because it makes waiting short, sharing fair and failures cheap.

**Order.** Two classes. Quick tests go first whenever a core comes free. They can have 50 cores about two seconds after submission and finish in about 100 seconds, so there is no need to stop anyone's work. The class is decided by total size, not by asking. Quick tests average 42 cores during the day, but they are capped at half the pool and each person has a small quick allowance, so splitting a sweep into fake quick tests gains nothing. Below them, sweeps share cores by person: the next free core goes to whoever has used least recently. Ten sweeps from one person would fill the pool for 5.4 hours if served in order; this way colleagues still get their share.

**Data near the work.** Each machine keeps files on its local disk and drops the least used. The hot 2 TB fits in 4 TB. The scheduler prefers a machine that has the file, waits a few seconds at most, then uses any machine, which also spreads popular files. Even with 20% fetched, storage delivers 2.6 GB/s. The 200 groups of settings in a sweep share each file, so real demand is lower.

**Scheduler.** One active process with a standby, keeping its state in one replicated database. It handles about 26 pieces a second, which is a small load. If it stops, running pieces finish and results are saved; only new starts wait.

**Strategies that carry state.** Their days run as a chain, saving state after each day. A single test takes 250 × 20 seconds, about 83 minutes. More machines do not help, so the page says so at submission. Starting each day from guessed state would be faster but changes the answer, so the researcher has to choose that.

**Repeatable runs.** Each submission records the exact program image, settings, data version and random seed. Pieces have no network access. Amounts are kept in whole units where possible, and the processor type is recorded, because decimals can differ slightly between machines. The same record lets us reuse a piece that was already computed.

**Results.** Detail is 1.6 TB a day. Keep it for a week (11 TB of the 20) and keep summaries for good. Older detail can be computed again when needed.

## What breaks

- **A machine dies.** Its pieces have no sign of life and run again elsewhere: 20 seconds lost each, or one day of a chain.
- **It was only cut off.** The piece finishes twice. Output goes to a temporary place and is then recorded under the piece's key, once. The second is dropped.
- **Faulty code.** One piece runs before the other 49,999. A crash inside the program is not retried, and several of them stop the submission. A lost machine is retried up to three times, so a piece that kills machines is also caught. Memory is capped per piece.
- **Quarter end.** Demand doubles, so about 5,100 core hours are rented, for about $100 a day. The link is the difficulty: fetching a file for each piece would be over 400 TB a day, and 10 Gb/s carries 108. So copy the hot 2 TB once (27 minutes) and send only work that uses it. The 30-second warning is longer than a piece, so work can finish.

## Alternatives rejected

- **First come, first served.** It causes the first complaint.
- **Machines reserved for quick tests.** They sit idle all night, and are too few in the busy hour.
- **Stopping sweeps to make room.** It wastes work to save about two seconds.
- **Buying more machines.** The pool is not full, and more cores would only press harder on storage.
