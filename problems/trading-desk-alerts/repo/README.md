# Desk alerts

A trading desk wants to be told when something needs attention: a price that has moved far, too many shares, or both
together. Traders describe small conditions and build larger ones from them. An *alert* watches such a condition and
fires when it comes true. This program follows the prices, the position and the orders of one desk, and records every
alert that fires.

Everything is in memory and single-threaded. Prices are whole cents above zero. The *position* in a symbol is the number
of shares that the desk holds. It is below zero if the desk has sold shares that it did not have. The *open* shares of a
symbol are those in our orders that have not traded yet.

No number in a call is above 1,000,000,000, and no limit is below -1,000,000,000. A program gets at most 200,000 calls,
and its alerts fire at most 1,000,000 times. All totals fit in 64 bits. Callers never build a chain of more than 100
conditions, each using the next, so the program does not have to check that.

## Methods

| Method | Meaning |
|---|---|
| `AlertDesk()` | Starts without conditions and alerts |
| `addCondition(name, text)` | Adds a condition. Returns false, and adds nothing, if another condition has the name or if the text uses a condition that does not exist. |
| `addAlert(name, when, again)` | Adds an alert that uses two conditions, which may be the same one. Returns false, and adds nothing, if another alert has the name or if one of the conditions does not exist. |
| `price(symbol, price)` | The latest price of the symbol |
| `noPrice(symbol)` | The price of the symbol is not known any more, for example because the connection failed |
| `order(symbol, shares)` | We have sent an order, so this many more shares are open |
| `cancel(symbol, shares)` | This many open shares are cancelled |
| `fill(symbol, side, shares)` | This many open shares have traded. `side` is `buy` or `sell`. |
| `value(condition)` | True, false, or null if the value is unknown or the condition does not exist |
| `isArmed(alert)` | Whether the alert is armed, and false if it does not exist |
| `fired(since)` | The names of all alerts that have fired, in order, without the first `since` of them. An alert that fired twice is there twice. The list is empty if there are no more. `since` is at least 0. |

`shares` is at least 1. `cancel` and `fill` never name more shares than are open. Conditions and alerts have separate
names, so one of each may have the same. Names and symbols have no spaces.

The text of a condition has one of these forms. It is always well formed, with one space between two words.

| Text | Meaning |
|---|---|
| `price ACME above 100` | The price is higher than 100. With `below`, it is lower. |
| `position ACME below -500` | The same for the position |
| `open ACME above 0` | The same for the open shares |
| `all big late` | All of these conditions together. There is at least one, and one may be named more than once. |
| `any big late` | At least one of them. Again, there is at least one, and one may be named more than once. |
| `not big` | The opposite of one condition |

## Files

- `desk`, in Java and C++ `AlertDesk` and `alert_desk`: the methods above
- `market`: prices, positions and open shares
- `condition`: what all conditions have in common
- `level`: a condition that compares a number of the market with a limit
- `group`: `all` and `any`
- `opposite`: `not`
- `reader`: makes a condition from its text
- `alert`: one alert, and whether it is armed
- `history`: the names of the alerts that have fired

## Rules

1. **Known and unknown.** A number that is equal to the limit is neither above nor below it. A condition on a price is
   unknown while the price is not known. Every price is unknown at first. Positions and open shares start at 0 and are
   always known.
2. **Conditions made of others.** `all` is false if at least one part is false. If not, it is unknown if at least one
   part is unknown, and true otherwise. `any` is true if at least one part is true. If not, it is unknown if at least one
   part is unknown, and false otherwise. `not` of unknown is unknown.
3. **Only what came before.** A condition uses only conditions that were added before it.
4. **Armed or not.** An alert fires when it is armed and its `when` condition is true. Then it is not armed any more. It
   is armed again once its `again` condition is true and its `when` condition is not true. Unknown is not true. Nothing
   else arms or disarms it. A new alert is armed, unless its `when` condition is true already.
5. **One step.** Each use of a method is one step. What lies between its beginning and its end does not count. After every
   step each alert is looked at, whether somebody asks or not.
6. **Order.** Alerts that fire in the same step are recorded in the order in which they were added.
