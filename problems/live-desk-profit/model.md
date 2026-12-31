## Questions worth asking

Profit since when, and at which price? Can trades change later? Must numbers on one screen add up? How fresh is fresh enough? The answers show that this is a small system by volume and a hard one by meaning: one-second refresh, but corrections, transfers, three closing times and people who check the sums.

## Numbers

- Prices change 50,000 times a second and each instrument is in five books on average: 250,000 row updates a second. Valuing all 150,000 rows once a second is less work, a few milliseconds of simple arithmetic.
- 2,000 fills a second is 0.4% of what one process can apply.
- Replaying a full day of 4 million fills takes 8 seconds.
- One price per instrument per second is 41.5 GB a day, at 16 bytes each.

So one process can do all of it. That is useful, because one process can keep everything consistent.

## Design

**The formula.** For each book and instrument:

profit today = position now × price now − opening position × last close + cash from today's trades

Buying is negative cash and selling is positive. There is no matching of sales to purchases. Rows can be added up to books, desks and the firm, and undoing one fill is one subtraction. Amounts stay in the instrument's own currency until the end, then use one set of exchange rates. That leaves out currency gains on what we hold, so I would ask whether management wants them shown.

**One ordered log.** Eight readers, one per trading system, append fills to a single replicated log, held at two nearby sites plus a third copy. A reader checks its source's message numbers, asks for missing ranges, and also appends a "source complete up to here, at this time" record. A transfer between books is one record with two sides, so it can never be half applied. Closing prices and "desk X has closed" are records too.

**Applying fills.** State is kept by source and fill id: the highest version seen and its details. A higher version removes the old effect and adds the new one. An equal or lower version is ignored. So repeats are harmless, and a correction that arrives before its original still wins. Six days of fills at about 100 bytes each is 2.4 GB of memory.

**One moment for prices.** Each second, a sampler writes a numbered set of all prices and exchange rates to storage, and puts its number in the log. When the calculator reads that record it values every row with those prices and the trades so far, then publishes one numbered view. Every total is the sum of rows in that same view.

**Screens.** Two view servers hold the newest view, check permissions and send each screen its visible rows: under 1 MB a second in total. A fill takes about 0.12 s to arrive, up to 1 s to be included and 0.12 s to go back out, which is inside 2 seconds.

**Closing.** When a desk closes, its current position becomes its opening position and its cash returns to zero. The last live price stands in, marked provisional, until the official one arrives. The firm's figure is the sum of the desks, each since its own close, and the screen shows those times. A corrected fill or close from an earlier day changes the opening position or its price. The profit up to that close goes on the prior-day line. Yesterday's published figure stays.

## What breaks

- **The calculator dies.** A second one reads the same log and prices, so it already has the same numbered views. If both die, load the latest saved state and replay: 8 seconds even for a whole day.
- **A source goes silent.** Its "complete up to" time stops moving. The desks that use it are marked incomplete, and so is the firm total. Quiet and broken look different because a healthy source keeps sending its latest number.
- **An old price.** It shows its age. A missing price is flagged and never treated as zero.
- **A disputed figure.** Load the state saved before that second, replay to the log position of that view and use its price set. Comparing two views row by row gives the reason. Thirty days of price sets is 1.25 TB.
- **Our own mistake.** Every night, compare positions with the official books.

## Alternatives rejected

- **Update on every price.** More work, and totals never belong to one moment.
- **Split by desk.** Natural, but the firm total then needs all parts to agree on a moment, and transfers cross the split. At ten times the load one process is still at 4%. If valuation became slow, such as for complex options, I would split only the valuation, using the same view number.
- **Match sales to purchases.** Needed for tax, but a late correction would redo every later match.
- **Add everything up in a database for each screen.** 200 screens a second over 150,000 rows, each at a slightly different moment.
