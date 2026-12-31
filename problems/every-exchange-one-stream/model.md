# Model answer

**The idea.** For each exchange, work out one thing: the earliest place in time order that a message still to come from it could
have. A waiting message is safe when it comes before that place for every exchange, so only the smallest of these
places matters. Keep the waiting messages in a priority queue in time order, and pass on from the front while it is below that limit.

**The limit of one exchange.** Find the lowest number that can still arrive: it has not arrived, and at least one line has not yet passed it.
Its time is unknown, but it cannot be before the latest `sent` that arrived among the lower numbers. So the place is that
`sent`, then the exchange, then the missing number. If nothing has arrived below it, the time is 0, which comes
before everything.

Comparing all three parts settles every tie without special cases. A waiting message with the same time from a lower
exchange is safe. One from a higher exchange is not. Within the exchange itself, numbers below the gap are safe and those
above it wait.

**Two lines.** Because a line never changes the order, the highest number from each line is all we need to know about it. Every number up to
the lower of the two has arrived or is lost. No timer is needed.

**Cost.** Each message enters and leaves the queue once, at a logarithmic cost. The lowest missing number only moves
forward, so all its steps together are at most the highest number of each exchange. The smallest limit is found by looking at 16
exchanges for each row, which is cheap. With thousands of exchanges, those limits would need a heap or a tree as well.

**Traps**

- Throwing a second copy away at once. The message is old, but it says how far that line has come. It may show that another number is
  lost, and so release messages.
- Giving a number up when the first line passes it. The slower line may still bring it.
- Using the highest `sent` seen from an exchange as its limit, although a lower number is still open.
- Using the `sent` of the row that came in last. When a slow line fills a gap, that time is older than what is already known.
- Forgetting an exchange that has sent nothing yet. It holds everybody back.
- Sorting all waiting messages after every row. One silent exchange makes tens of thousands wait.

**Worth saying out loud.** "One quiet exchange stops the whole stream. In production I would ask for heartbeats, which are regular messages that
say 'nothing before this time', or give up waiting after a set time and accept that late messages are then out of order. I would
also report lost numbers, because somebody may want to request them again."
