## Read first

Follow one order from `submit` to `filled` and write down which file holds which fact. Two sets of orders look alike and are not the same. The lists that clients see hold *working* orders. The limit must count every order that *may still be filled*, and that includes orders waiting for the answer to a cancel request.

## Task 1

**Too much risk.** `Exposure` asked the order store for working orders. An order left that list as soon as we asked for a cancel, so its shares no longer counted, although the exchange could still fill them. Give the exposure its own question to the store: orders that are not finished. Changing what `working` returns also repairs the failing test, but then `working` and `cancelAll` show orders that are already being cancelled.

**Missing shares.** `FillLog` kept only the highest number seen for each order and dropped anything below it. That is right only if messages arrive in order, and rule 4 says they do not. Keep the set of numbers, for each order separately, because the exchange starts at 1 again for every order.

## Task 2

`replace` is small, but four rules speak about it:

- The limit check gets the *extra* shares, not the new size. The old ones are already counted.
- An order that grows moves to the back. One that shrinks or keeps its size does not move.
- An accepted request writes one journal line.
- A refused one changes nothing, so check first and move afterwards.

An assistant that sees only `OrderDesk` will often send "cancel and submit again". That loses the filled shares and writes the wrong lines.

## Task 3

Three things grow during the day, and each needs its own answer: all orders (keep each client's working orders in their own ordered map), the open orders of the large client (keep open buys and sells for each client and symbol), and the journal (keep the lines by client, with one counter for all).

An exposure question then walks through the client's symbols, at most ten, and multiplies by the latest price. Do not keep the total in cents. A price change alters it for every client with that symbol, and no order event tells you so.

The kept counts must follow every event: accepted submit, accepted replace, fill, and `cancelled`. A cancel request is *not* one of them. This is the first bug again, and it returns easily here.

Moving an order to the back needs care in both languages. Putting an existing key into a `dict` or a `LinkedHashMap` again keeps its old place. Remove it first.

**Cost.** Each request and message is O(1), plus the client's symbols for a limit check. `journal` costs only the lines it returns.

## Out loud

A strong candidate says which rule a change could break before asking for it, shares that rule and the files with the assistant, and reads the proposal with that rule in mind. For production they add a check that works out the exposure from all orders once in a while and compares it with the kept one.
