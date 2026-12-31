# Model answer

**The idea.** Split the job in two: turn both logs into the same kind of record, then match records without caring
where they came from.

**Reading.** Put each value in one exact form. Time becomes milliseconds since midnight. Price becomes a whole number
of ten-thousandths, so `101.5` and `101.5000` are the same number. The side becomes one letter. Apply cancels while reading,
so that the matching never sees a void trade.

**Matching.** Symbol, side, quantity and price must be equal, so group the broker's trades by those four together. In each
group, sort by time. Then take our trades in time order. Broker trades at the front of a group that are too early for
this trade are also too early for all our later ones, so drop them for good. If the front one is within
tolerance, it is the earliest that fits: take it. Otherwise our trade is missing.

**Cost.** Sorting dominates, at `n log n`. Every broker trade leaves its group once, so the matching is a single pass, even when
one symbol at one price makes up most of the day.

**Traps**

- Scanning a group from the start for every trade. It is quick on test data and quadratic on the busiest symbol.
- Padding decimals on the wrong side: `.5` is 5,000 ten-thousandths, not 5.
- Matching in log order when the lines are not in time order. An early trade can lose its partner to a later one.
- Taking the *nearest* broker trade instead of the earliest. It looks more sensible, but breaks the stated
  rule and can leave more trades unmatched.
- Sorting the report. Matching runs in time order, but the output follows the order of each log.

**Worth saying out loud.** "Equal times fall back to log order, which a stable sort gives me for free. In production I would not
trust every line to be valid: I would collect bad lines and report them, because one broken line should not stop
the evening check, and must not disappear silently either."
