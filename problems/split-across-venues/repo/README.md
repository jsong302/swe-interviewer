# Order router

Splits large stock orders across several venues (exchanges and other places to trade), keeps track of what each venue has
filled, and works out what the whole order cost.

An *order* comes from a trader. The router cuts it into *children*: a child is one instruction to one venue, for a
quantity at the price the venue shows. A venue answers with fills, and in the end says that it is done with the child.
Venues send their messages late and sometimes twice.

Everything is in memory and single-threaded. Quantities are shares. A quote may show size 0; all other quantities, and
lots, are at least 1, and a `done` may have total 0. Prices are whole cents. Fees and money totals are in
hundredths of a cent, so that a fee of 30 is 0.30 cents a share. A negative fee is money the venue pays us.

## Calls

`side` is always the side of our own orders, `buy` or `sell`. A quote for `buy` is what our buy orders can trade with.

| Call | Meaning |
|---|---|
| `Router()` | Starts without venues |
| `addVenue(name, fee, lot)` | Adds a venue with its fee for each share and its lot size. Returns false, and changes nothing, if the name is taken. |
| `quote(venue, side, price, size)` | The venue now shows `size` shares at `price`. Replaces its last quote for that side. An unknown venue is ignored. |
| `submit(order, side, quantity, limit)` | A new order. Sends what it can at once and returns the children sent. If the order id is taken, nothing happens and the list is empty. |
| `route(order)` | Sends what it can of the shares not sent yet, and returns the children sent. An unknown order gives an empty list. |
| `fill(child, fillId, quantity)` | The venue reports shares filled at the child's price. Returns whether the report was accepted. |
| `done(child, total)` | The venue will fill nothing more of this child. `total` is what it filled altogether. Returns whether the message was accepted. |
| `status(order)` | Four numbers: shares filled, shares open, shares not sent, and money. An unknown order gives four zeros. |

Children are numbered 1, 2, 3 and so on, in the order sent, across all orders. A child is returned as text:
`"<number> <venue> <quantity> <price>"`. The money in `status` is what the filled shares cost a buyer including fees, or
what they brought a seller after fees.

## Files

- `router`: the calls above
- `side`: what differs between buying and selling
- `venue`: a venue, its terms and its quotes
- `order`: an order as the trader gave it
- `child`: one child and how far it is
- `children`: all children, and how many shares are open where
- `ledger`: the fills of each order
- `ranking`: which venues suit an order, best first

## Rules

1. **Never too many.** The shares of an order that are filled or open never add up to more than its quantity. A share is
   open from the moment it is sent until its fill is reported or the venue has said that it will not fill it.
2. **Late reports.** Fills can be reported after `done`. When a child is done, the shares beyond `total` are free at
   once and can be sent elsewhere. Shares inside `total` stay open until their fills are reported.
3. **Limit and ranking.** The limit applies to the price without the fee. Among the venues within the limit, the one with
   the best price after its fee comes first: the lowest `price + fee` for a buyer, the highest `price - fee` for a
   seller. Of equal ones, the venue added first comes first. One call sends at most one child to each venue.
4. **Lots.** The quantity of a child is a multiple of the venue's lot. The router sends as many lots as it can to the
   best venue, then goes on to the next with what is left.
5. **Shown size.** Shares that are open at a venue, for any of our orders, count against the size it shows if they are on
   the same side and at the same price. A reported fill takes its shares off the shown size, but not below zero, if the
   quote is still at the child's price.
6. **Nonsense and repeats.** Fill ids come from the venues, and each is unique only within its venue. A repeated fill is
   rejected. So is a fill for more shares than the child has open, a second `done`, a `done` with a total below what is
   filled or above the child's quantity, and any message about an unknown child. A rejected message changes nothing.
