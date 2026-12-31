# Model answer

**The idea.** At a price, two totals decide everything: the shares wanted by buyers whose limit is at least that
price, and the shares offered by sellers whose limit is at most that price. As the price rises, buyers drop out and
sellers join. These totals change only at a few prices: a sell order joins at its limit, and a buy order drops out one tick
*above* its limit. Between two such prices nothing changes. So go through the changes from the lowest price up, keep the two totals,
and look at one whole range of equal prices at a time.

**The best price inside a range.** All prices of a range give the same volume and the same surplus. Only the last rule
can separate them, so take `last` itself if it is inside, and otherwise the end of the range nearer to it. Then compare
the ranges by volume, surplus and distance, in that order.

**Why one price is always left.** The shares wanted never rise with the price, and the shares offered never fall. So the
prices with the largest volume lie next to each other without a gap. Wanted minus offered never rises either,
so the prices with the smallest surplus among them are again one block without a gap. In one block, only one price can be closest to
`last`.

**Cost.** Sorting the changes takes `n log n` for `n` orders. The walk is one pass. How far apart the prices are
does not matter, and the memory is at most one entry for each order.

**Traps**

- Trying only the prices that orders name. The answer may be `last`, or one tick above a buy order or below a sell order.
- Walking through every price from 1 upwards. That works on small examples and can mean a thousand million steps.
- Letting the buyer drop out at the limit instead of one tick above it.
- Comparing the surplus with its sign. More buyers than sellers and more sellers than buyers count the same.
- 32-bit totals. Three orders of the largest size are already too much.
- Returning a price when nothing can trade.

**Worth saying out loud.** "I read the price rule as any whole price, not only prices that somebody asked for, so I
handle ranges. The total cost comes from the sort. If orders kept arriving and the exchange wanted to show
the expected price all the time, I would keep the totals by price in a structure that I can update, instead of starting again
for each order. Which orders are filled on the side with too many shares is a separate question that needs its own
rule."
