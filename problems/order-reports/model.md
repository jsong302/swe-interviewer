# Model answer

**The idea.** Store facts, not a status. The facts of an order are its reported size, the sum of its trades, and whether a cancel has arrived. The status is worked out from them when somebody asks. Adding to a sum and setting a mark give the same result in any order, so late reports need no special case. Repeated trades are the only thing left to recognise, and the trade number does that.

A design that moves an order from one status to the next works in stage 1 and breaks in stage 2. Its rules are about which report may follow which, and that is exactly what is no longer known.

**Ids that belong together.** After a replace, two ids mean one order. The sum of the trades and the cancel belong to the order, so keep them under its newest known id. The size belongs to the id it was reported with. When a link arrives, move the facts of the old id to the newest id behind the new one. Every other method first asks for the newest id and then does what it did before.

**Finding the newest id.** The links form a chain, which may have 50,000 steps. After each search, let every id on the way point straight to the newest one. A long walk then happens only once.

**Cost.** Without the last step, one question about the first id walks the whole chain. With it, the average cost of a call is O(log n) at most. One single call may still take O(n). Memory grows with the number of ids and trades.

**Traps**

- Refusing trades after a cancel. They traded before it, and only their report is late.
- Recognising repeats by equal content without the number. Two trades of the same size are common.
- Letting a late `accepted` for the first id overwrite the size of the order.
- Taking the size of the `replaced` report that arrived last. It may be an old one.
- Reading `newSize` as what is left. It includes what has already traded.
- Showing a negative amount when more has traded than the new size.
- Joining a repeated `replaced` report a second time.
- Following the ids with a recursive method. With 50,000 ids it can run out of stack, so use a loop.

**Out loud.** A strong candidate asks early whether a status can be stored at all once reports are mixed up. They name the race in one sentence: the exchange was trading while our request travelled, so its answer describes a state we did not know. They say that finished orders and their trade numbers can be dropped only when no late report can come, usually at the end of the day. They also suggest an alarm for orders that stay `unknown` for long. The class cannot tell a late report from a lost one, so somebody must compare the order with the exchange.
