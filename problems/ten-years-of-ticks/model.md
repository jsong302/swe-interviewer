## Questions worth asking

What do real queries look like? How uneven are the instruments? Does old data change, and must an old study give the same answer? The answers create the two hard parts. Queries come in two shapes that want opposite orderings, and history is corrected while old results must stay repeatable.

## Numbers

- One day is 5 billion × 12 bytes = 60 GB. Ten years is 151 TB.
- Bulk storage costs $3,780 a month for one copy and $7,560 for two. Three copies on fast disk would cost about $45,000, against a budget of $10,000.
- An average instrument has 100,000 events a day, or 1.2 MB. A year of it is about 300 MB. A year of the busiest is 605 GB.
- All instruments for an average minute is 154 MB, but only if the data is ordered by time.

## Design

**Files in bulk storage, query machines separate.** Files are never changed after writing. Each field is stored together, in blocks, and the lowest and highest instrument and time of each block are recorded.

**Two orderings of the same events.**

1. *By instrument, then time.* Each day is cut into files of about 256 MB, roughly 240 a day. A busy instrument gets several files of its own; thousands of quiet ones share one. One file per instrument would mean 126 million files. A year of an average instrument is about 252 small reads, 32 at a time, so well under a second or two.
2. *By time received, all instruments together.* A minute is 154 MB on average and about 1.5 GB at the open.

**Last value at a moment.** A quiet instrument may not have traded for hours. So the second ordering also stores the current state of every instrument every five minutes: 50,000 × about 100 bytes = 5 MB, 78 times a day. A query reads one of these and at most five minutes of events.

**Why pay for a second copy?** With only the first ordering, the 800 "everything" queries an hour would each read half of a 60 GB day: 6.7 GB/s, or seven machines at $10,500 a month. The copy costs $3,780.

**Catalogue.** A small transactional database lists the files that make up each version of the data. A query runs against one version: the newest by default, or one it names. Every result records its version.

**Corrections.** A day's corrections are about 6 MB, so they go in small extra files, in both orders. Readers merge them in. They include any saved five-minute states that the correction changes. There is no need to rewrite 60 GB. A replaced day is written as new files: about 1.4 TB a year for both orders, or $360 a month after ten years. Old files stay, because old versions refer to them. A correction also has a received time, so a strategy test can ask for the data as it looked at that moment.

**Loading.** After the close, sort and compress into both orders. On 64 cores that is a few minutes. Check counts against the recorder, then add both sets of files to the catalogue in one transaction. A failed load leaves only unlisted files, to be cleaned up.

**Names.** Data is stored under permanent ids. A name plus a date range may map to several ids, and the query shows which it used.

**Query machines.** The first shape needs 1.3 GB/s in the busiest hour and the second now needs little. Eight machines leave room for short waits. The year of the busiest instrument reads about 300 GB, so 38 seconds on eight. Large jobs have their own queue, run at night and use spare capacity by day. One job over the 100 busiest for five years reads about 19 TB, or 40 minutes on eight machines; ten take under seven hours.

## What breaks

- **A strategy test uses exchange time.** It sees prices before we had them. Received time is the default order, and tests must opt out.
- **A query machine dies.** Files are untouched, so its pieces run elsewhere.
- **The catalogue is lost.** Nothing can be read safely, so it has a standby and backups.

## Alternatives rejected

- **A database cluster on fast disks.** Quick, but over four times the budget, and mostly holding data that nobody reads this week. Fast disk is worth having as a cache for popular files.
- **Editing in place.** Simple, but last year's study can never be repeated.
- **Only one ordering.** It is defensible with fewer "everything" queries. At 40% it costs more than the copy.

This design is poor for today's prices and for single-event lookups. Nobody asked for either.
