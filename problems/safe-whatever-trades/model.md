# Model answer

**The idea.** For one symbol, keep three numbers: the position, everything open to buy, and everything open to sell. The highest position we can reach is position plus buys. The lowest is position minus sells. Every other mix ends between the two, so the furthest from 0 is one of these ends: the larger of `position + buys` and `sells - position`.

**Groups.** Trades in one symbol do not limit what can trade in another. So all symbols can be at their worst at the same time, and the worst total of the group is the sum of the worst cases of its symbols. One order changes one term of that sum. If the worst case of the symbol goes up by 40, every group that holds it goes up by exactly 40. Keep one total per group and move it by the difference.

**One kind of limit.** A symbol behaves like a group that holds only itself. Then `send`, `worst` and `setLimit` need no second case.

**While orders are open.** A trade takes its size out of the open amount and moves the position by the same size, as one step. A cancel takes out what is left. Both go through the same method as `send`, which works out the difference and hands it to the groups. For a buy, `position + buys` stays the same and the lowest reachable position goes up. So a trade can only make the range smaller, and `worst` never gets larger.

**Cost.** `send`, `fill` and `cancel` cost O(g) for the g groups of the symbol. `worst` and `setLimit` are O(1). All of these are averages, because names and ids are found in hash tables. Memory follows symbols, group memberships and open orders.

**Traps**

- Letting an open buy cancel out an open sell. The market decides which of them trades.
- Adding both open amounts to the size of the position. This refuses orders that make us safer.
- Changing the first group and then finding that the second one refuses. Check everything first, then record.
- Starting a new group from the positions alone, without the open orders.
- Giving back the whole size on a cancel after part of the order has traded.
- Refusing every order when we are over a limit. The orders that bring us back must get out.

**Out loud.** A strong candidate says at once that a check on the current position is not enough, because the orders already sent can still trade. They argue with two ends of a range instead of listing mixes. They name the price of this rule: it is strict, so a trader who quotes both sides uses more of the limit than they may expect. For production, they add up the totals again from time to time and raise an alarm if they differ. They also say that an order counts until the exchange confirms the cancel, not from the moment we ask for it.
