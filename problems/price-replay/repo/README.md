# Price replay

Shows what a trading strategy would have done on past days. It replays old prices, works out which of the strategy's
orders would have traded, charges the broker's fees, and keeps the accounts.

The strategy is other code. It gets each *bar* as soon as the bar is over, and may send and cancel orders at any time.
A bar sums up what one *symbol* (one stock) traded between two moments: the first price, the highest, the lowest, the
last, and the *volume*, which is the number of shares traded in the whole market.

Everything is in memory and single-threaded. Times are whole milliseconds and never go backwards from one call to the
next. The time of a call to `bar` is the end of the bar. The bars of one symbol come in order and do not overlap, but
there can be gaps between them. Bars of different symbols can overlap. A bar can have volume 0. Then none of our orders
trades in it, but its prices count as usual. Prices are whole cents for one share, and money is in cents.

These bounds always hold. Prices are from 1 to 10^8, and limits from 0 to 10^8. A volume is at most 10^12. `rate` is at
most 10^4, `minimum` 10^6, `delay` 10^9, and a time 10^13. The shares we hold, those we owe and those in unfinished
orders are never more than 10^7 in all, and neither are the shares one order trades. Cash and costs stay between -10^15
and 10^15.

## Calls

`side` is `buy` or `sell`.

| Call | Meaning |
|---|---|
| `Simulator(cash, delay, share, rate, minimum)` | The cash at the start and the settings used by the rules below. `share` is from 1 to 100. The others are at least 0. |
| `place(symbol, side, quantity, limit, now)` | The strategy sends an order for at least one share. A `limit` of 0 means a market order, which trades at any price. Returns the order's number: 1, 2, 3 and so on, across all symbols. |
| `cancel(order, now)` | The strategy sends a cancel. Returns false, and changes nothing, if the order is unknown, has traded completely, or was sent a cancel before. |
| `bar(symbol, start, end, first, high, low, last, volume)` | Replays one bar. Returns what the strategy's orders traded in it. |
| `order(order)` | Two numbers: the shares that the order has traded, and its fee so far. Two zeros if it is unknown. |
| `position(symbol)` | The shares held. Below zero if more were sold than bought, which is allowed. |
| `result()` | Four numbers: cash, value of all shares held, costs, and deepest fall |

A trade is returned as text: `"<order> <quantity> <price>"`. Buys come before sells, and each side is in the order of
rule 4. Cash can go below zero.

## Files

- `simulator`: the calls above
- `bar`: one bar
- `side`: buy or sell
- `order`: one order and how far it is
- `book`: the orders of one symbol
- `exchange`: what the orders trade in a bar
- `fees`: what the broker charges
- `account`: cash, shares and costs
- `history`: how the total developed

## Rules

1. **Nothing too early.** Orders and cancels arrive `delay` ms after the strategy sends them. An order can trade only in
   bars that start at the moment it arrives or later. It can still trade in a bar that starts before its cancel
   arrives, but in no later one.
2. **Price.** A market order trades at the first price of the bar. A buy order with a limit trades only if the lowest
   price is below its limit. It then pays its limit, or the first price if that is lower. A sell order with a limit
   trades only if the highest price is above its limit. It then gets its limit, or the first price if that is higher.
3. **Share of the market.** In one bar, all our buy orders together trade at most `share` percent of the bar's volume,
   rounded down to whole shares. The same holds for our sell orders, counted separately.
4. **Who goes first.** On each side, market orders go first, then the highest limit for buys and the lowest limit for
   sells. Of equal ones, the lower number goes first. Each order takes as much as it can before the next one. What does
   not trade stays for later bars.
5. **Fees.** An order that has traded costs `rate` cents for each share it traded, and at least `minimum` cents in all.
   Fees are taken from the cash at the moment of each trade.
6. **Result.** Shares are valued at the last price of the latest bar of their symbol. The total is cash plus value. It
   is noted at the start and after every bar. The deepest fall is the most that the total ever lost, from one of these
   moments to a later one.
