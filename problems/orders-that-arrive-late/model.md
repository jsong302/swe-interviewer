# Model answer

**The idea.** Our messages travel for a fixed time, so they arrive in the order in which they were sent. Keep them in a plain queue. Before each event of the market, take out everything that arrives earlier and apply it. After that, the class only thinks about orders that are really in the market.

**Finding the orders.** A trade fills orders in two groups. Those at better prices, buys above the trade and sells below it, are complete at once. Those at the trade's own price move forward by its size. With the prices of each side sorted from the best one, the first group is always at the start. Each order leaves only once.

**The place in the line.** At one price, a trade does the same thing to all our orders. So do not change the orders. Keep one number for the price: everything that has traded there since we started to count. When an order arrives, add three numbers: what has traded so far, what stands in front, and its own size. The order is complete when the number of the price reaches this sum. The sum never changes, so the orders at one price can be sorted by it, and a trade only looks at the first ones.

**The filled size** is worked out on request. The sum minus what has traded is what the order still waits for. If this is more than its size, others are still in front, and the answer is 0.

**Cost.** `send` and `cancel` only join the queue, in O(1). The next event of the market pays for all messages that have arrived, up to O(log n) for each, where n is the number of stored orders. Each order also leaves once, for O(log n), and the completed ids are sorted. So a single trade can take long, but the cost per call stays small over the day. `filled` is O(1) on average. Java and C++ remove a cancelled order at once. The Python heap keeps it until it reaches the top, so there n includes these orders.

**Traps**

- Letting an order trade at the exact moment of its arrival.
- Applying a cancel when it is sent. The time in between is the point of the second stage.
- Looking up the people in front when the order is sent, not when it arrives.
- Giving all of a trade to the people in front, although they needed only a part of it.
- Filling only the size of the trade when the market went past our price.

**Out loud.** A strong candidate says what each rule does to the result. A replay without the delay or the line shows profits that nobody can earn. They point out that the rule about people in front is strict, because some of them do cancel. Filling all of our order when the market goes past is kind, because the real trade may have been small.
