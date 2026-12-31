# Trader price screens

An exchange publishes its order books. A book holds, for one symbol, how many shares buyers offer to buy at each price
(bids) and sellers offer to sell at each price (asks). This program builds the books from the messages of the exchange
and tells the screens of our traders what to show: the best price and its size on each side. The best bid is the highest
one, the best ask is the lowest one.

Traders cannot read every change on a busy day. A screen therefore asks for news when it is ready to draw, and gets only
the latest state of each symbol. Everything is kept in memory. Prices are whole cents above zero, sizes whole shares.

## Files

| File | What it does |
|---|---|
| PriceBoard | The entry point. Messages from the exchange and requests from screens |
| Channel | The message numbers of one channel, and its symbols |
| LevelUpdate | The message that a size has changed |
| Book | The order book of one symbol, and whether we can trust it |
| Levels | One side of a book |
| Quote | What a screen shows for one symbol |
| Screens | What each screen is watching and what it still has to be sent |

Methods of `PriceBoard` are in camelCase in every language, because other programs call them by name.

## Using it

- `addSymbol(channel, symbol)` is called for every symbol before the first message and the first screen. The exchange
  splits its symbols over several channels. Each symbol belongs to one channel, and its book starts empty.
- `update(channel, number, symbol, side, price, size)` is a message. The total size at this price is now `size`, and 0
  means that nobody is left there. The side is `BID` or `ASK`.
- `snapshot(symbol, number, bids, asks)` is a complete book, with each level as a pair of price and size. It returns
  whether it was used.
- `watch(screen, symbol)` and `unwatch(screen, symbol)` return false if there was nothing to do.
- `poll(screen, count)` returns the next texts for a screen, at most `count` of them. `count` is at least 1. A screen
  that never watched anything gets an empty list.
- `quote(symbol)` returns the present text of a symbol.

The text of a symbol is `ACME 500@99 300@101` when the best bid is 500 shares at 99 cents and the best ask 300 shares at
101 cents. A side without orders is `-`, as in `ACME - 300@101`. For a symbol we cannot trust it is `ACME UNSURE`.

## Rules

1. **Numbers tell us what we missed.** Each channel numbers its messages 1, 2, 3 and so on, over all its symbols
   together. A message is ignored if its number is not higher than every number received on that channel before. When a
   number is skipped, the missing message is lost for good, and it may have been about any symbol of the channel.
2. **Never show a price that may be wrong.** A symbol is unsure from the moment a message that may have been about it is
   missing. Its text is then `UNSURE`. Only a snapshot makes it sure again. This holds even if a snapshot that was used
   earlier already included the missing message: we ask for a new one.
3. **A snapshot has a place among the messages.** It includes all messages of the channel up to its `number`, and none
   after it. It comes on another line, so it may be behind the messages we have received, or ahead of them. It is used
   only if the symbol is unsure and no message after `number` is missing. The book must then hold the snapshot and every
   later message, including those that came while the symbol was unsure. A message that the snapshot includes must not
   change the book again, whenever it arrives.
4. **A screen gets news only.** A symbol that a screen starts to watch, or watches again after `unwatch`, waits to be
   sent to it in any case. After that, a symbol waits exactly as long as its text differs from the last text that was
   sent for it to this screen.
5. **The longest waiting goes first.** `poll` sends symbols in the order in which they started to wait. A symbol keeps
   its place while it waits, however often it changes, and is sent with its present text. If it stops waiting and starts
   again later, it goes to the back.
6. **One call is one step.** Screens see the state after a call, and nothing in between. When one call makes several
   symbols start to wait, they do so in the order in which they were added to the channel.
