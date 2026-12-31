# Model answer

**The shape.** A function with `yield` is a generator. Calling it runs nothing. Each request for a batch runs it up to the next `yield`, and there it stops with its variables intact. So it reads only what the current batch needs. A function that returns a list gives nothing back until the stream ends.

**Two ways to be complete.** When the sizes reach the limit, you know at once. Check this straight after adding the order, and hand the batch out before reading again. If the check comes at the top of the loop, the code gives the right batches one order too late. In a quiet market a full batch may then wait for minutes.

A change of symbol shows only when the next order has been read. That order has left the stream, so it must start the next batch. The end of the stream is the third case. Forgetting it loses the last orders without any error.

**One list for each batch.** `batch.clear()` would empty the list that the caller already holds. Give the name a new list instead.

**Cost.** Each order is handled once. Memory is one batch, however long the stream.

**What a strong candidate adds**

- A half-full batch in a quiet market waits for ever. A real system also needs a time limit, and a generator that is blocked while reading cannot provide one. That needs a read with a timeout, or an event loop.
- If the source raises an exception, it passes through the generator, and the orders in the unfinished batch are lost with it. Decide whether to send them first.
- If the caller stops early, orders that were read for the next batch are gone from the stream.
- `itertools.groupby` can do the split by symbol, and it reads lazily as well. `itertools.batched`, new in Python 3.12, only counts items, so it does not fit here.

**Worth saying out loud.** "For every batch I ask: when could I have known, at the earliest, that it was complete?"
