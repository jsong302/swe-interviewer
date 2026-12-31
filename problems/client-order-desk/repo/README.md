# Client order desk

A broker's desk takes orders from its clients and sends them to an exchange. The exchange fills an order in one or
more pieces, called fills, at whatever the market price is. Each client has a limit on how much it may have at risk.
This program keeps the orders, the positions and the limits of one trading day in memory.

A position is the number of shares a client holds in one symbol. It is below zero when the client has sold shares it
did not have. All prices, limits and exposures are whole cents. All sizes are whole shares.

## Files

| File | What it does |
|---|---|
| OrderDesk | The entry point. Requests from clients, messages from the exchange, and questions |
| Order | One order: its side, its size, how much is filled, and its state |
| OrderStore | All orders of the day |
| FillLog | Recognises fills that the exchange sends again |
| Positions | Shares each client holds in each symbol |
| Prices | The latest price of each symbol |
| Exposure | How much a client could have at risk |
| LimitCheck | Whether a client may add shares to the market |
| Journal | The record of the day |

Methods of `OrderDesk` are in camelCase in both languages, because other programs call them by name.

## Using it

- `setLimit(client, limit)` sets a limit, which may change during the day. A client without one has limit 0.
- `price(symbol, price)` gives the latest price of a symbol, above zero.
- `submit(id, client, symbol, side, qty)` returns `ACCEPTED`, `NO_PRICE` if the symbol has had no price today, or
  `OVER_LIMIT`. The side is `BUY` or `SELL`. An id is used for one `submit` only, even if that was refused.
- `cancel(id)` asks the exchange to cancel an order, and returns whether it did ask. It asks only for a working order.
  `cancelAll(client)` does this for each working order of a client and returns their ids.
- `filled(id, number, qty)` and `cancelled(id)` are messages from the exchange. They return whether the message was
  applied. Messages for an unknown or finished order are ignored.
- `working(client)` returns the ids of the client's working orders. `position(client, symbol)` and `exposure(client)`
  return numbers, 0 if there is nothing. `journal(client, count)` returns the last `count` journal lines of the client,
  oldest first, or all of them if there are fewer. `count` is at least 1.

## Rules

1. **Exposure is the worst case.** The open shares of an order are those that may still be filled. For each symbol, take
   the position the client would have if all its open buys were filled and nothing else, and the one it would have if
   all its open sells were filled and nothing else. The larger of the two sizes, ignoring the sign, times the latest
   price, is the exposure in that symbol. The exposure of the client is the sum over all symbols.
2. **The limit is checked before shares are added.** Shares may be added only if the exposure afterwards is at most the
   limit. There is one exception: if adding them does not raise the exposure, they are always allowed, so a client who is
   over the limit because prices moved can still reduce its risk.
3. **The exchange decides when an order is over.** An order is working until it is completely filled or we ask for a
   cancel. After we ask, the exchange may still fill it, partly or completely, until it answers `cancelled`. The exchange
   may also send `cancelled` when we did not ask. An order that is completely filled or cancelled is finished, and
   nothing changes it again.
4. **Each fill counts once.** The exchange numbers the fills of each order 1, 2, 3 and so on. A message may arrive more
   than once, and later than messages with higher numbers. The exchange never fills more than the open shares.
5. **The queue is the exchange's queue.** `working` and `cancelAll` list orders in the order of their places at the
   exchange. A new order joins at the back. An order that gets bigger loses its place and goes to the back. Any
   other change leaves it where it is.
6. **The journal is complete.** Every request that was accepted and every message that was applied adds one line for
   that order. `cancelAll` counts as one request for each order. Whatever was refused or ignored adds no line and changes
   nothing else. Lines are numbered 1, 2, 3 and so on across all clients. Settings and prices are not in the journal.

The lines look like this:

```
1 SUBMIT A7 BUY 300 ACME
2 FILL A7 100
3 CANCEL A7
4 CANCELLED A7
```
