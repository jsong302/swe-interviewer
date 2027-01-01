## Questions worth asking

What must we show years later? How late can messages be? How many warnings can people judge? The hardest request is "show why you did not warn". So every decision must be repeatable.

## Numbers

- The peak of about 1 million messages a second needs just over five cores. I use 15 and keep one free as a spare.
- The busiest family of instruments takes at most 35% of one core, so a family never has to be split.
- One day of messages is 47 GB. Seven years is 83 TB, about $2,070 a month. Even with results added, we can keep everything.
- People can judge 320 cases a day. The present rules raise 2,000.

## Design

**One record of everything.** All messages go into a replicated log, split by family. Each entry has the time it happened, the time we received it, its source and its number. Every part also gets each new rule version, each change in the accounts table, and a clock entry every 100 ms. A later correction is one more entry and changes no old one. So the log holds everything a decision depends on.

**Fast rules.** One worker handles all messages of a family, so a share and its option are seen together. Families are placed by measured load, so no worker gets more than 120,000 messages a second, 60% of its capacity. Rules about one person's own orders read a second log, split by person, with only our 10,000 messages a second.

Workers wait 4 seconds, then handle messages in the order they happened. Equal times are settled by source and number. No rule may depend on an order closer than 0.1 ms. Warnings come after about 5 seconds. The time comes from the clock entries in the log, never from the machine, so a second run gives the same result.

**Night run.** After 22:00 the same rule code reads the complete day. It takes about 17 minutes, the time of the busiest family on one core. A live warning that no longer holds is marked, never deleted. The run also writes a daily summary for each person and instrument, and the 60-day patterns read those.

**Warnings.** Warnings about the same person, family and pattern become one case, ranked by money and repetition. Named supervisors get person, instrument and time of a fast one at once, nothing more. Investigators judge the top 300 and 20 chosen at random from the rest. The random ones show what the ranking misses. The rest is kept, marked "not reviewed".

**Changing a rule.** Run the new version over 60 days: about 4 hours on 64 cores for a fast rule. Nothing trades at night, so each family and day can run separately. Compare cases gained and lost, above all the serious ones. Fewer warnings alone proves nothing. A second person approves.

**Evidence.** Every few minutes the log is copied to locked storage, grouped by family and still in log order. Each file carries a fingerprint that includes the one before it, and the latest goes to an outside auditor every day. That shows any change made later. For changes made before, another team runs a small recorder. It gets every message and table change directly from the sources and keeps fingerprints by source and number. Each night the locked copy is checked against them, and the source can send the original again. Check the lock's settings: in some products an administrator can lift it in one mode and not in another.

**Six years later.** Open that family, or that person's log, and run the day from its start with the rule version and accounts table of that moment. The worst family takes 17 minutes. For slow patterns, use the 60 daily summaries as they were that night. Summaries are kept 60 days longer than messages, so the oldest day still has its history. A second run can use the corrected owner, and the report shows both. Every program version is kept as a complete machine image. Each quarter we rerun old days, with and without warnings, and compare them with the results stored then. Before an image stops working, we move it to a new base and check it the same way.

## What breaks

- **A worker dies.** State is saved every 30 seconds with its log position, but only after all warnings up to there are stored. The spare takes over, and the store then refuses the old worker. Noticing takes 10 seconds and catching up 60, so warnings come within the two minutes. A warning's id is built from the rule version, the person and the ids of all its messages, so a repeat is stored once. A note "still to be sent" is stored with it, and sending is repeated until the supervisor's screen confirms. The screen shows each id once.
- **A source is hours late.** Numbers are checked for each source before the split into families. The latest number, sent every second, shows a gap or a silent source within seconds. Cases are marked "incomplete". When the gap is filled, that period runs again, with five minutes before and after, the longest a fast pattern can last. If an old day changes, its summary gets a new version and the slow rules that used it run again.
- **Nothing is raised.** Compare counts with the sources each morning. Known bad examples, for an invented family, run through the same workers all day. If they raise nothing, the system is broken.

## Alternatives rejected

- **Judge each message on arrival.** 4 seconds faster, but a late trade makes false or missed warnings.
- **Separate live and night programs.** Each can be faster. But one rule written twice can drift apart, so they must be compared on the same input all the time.
- **The other team's history.** Saves about $2,000 a month, but is corrected in place and no longer shows what we saw.
