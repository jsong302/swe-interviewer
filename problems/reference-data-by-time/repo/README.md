# Reference data by time

Holds the facts that trading systems need about instruments: lot size, currency, margin rate, symbol. Facts change at
known moments, so every question is asked for a moment in time. The data vendor sends its messages late, out of order
and sometimes more than once, and corrects old ones.

An *item* is an instrument or anything that instruments share facts through, such as a product or an exchange. Each item
may have one parent: an instrument's parent is its product, a product's parent may be its exchange.

Everything is in memory and single-threaded. Times are whole minutes since the start of 2000. Values are text.

## Calls

| Call | Meaning |
|---|---|
| `Catalog()` | Starts empty |
| `add(id, parent, start)` | Adds an item that exists from `start`. `parent` is null or an item added before. Returns false, and adds nothing, if the id is taken or the parent is unknown. |
| `end(id, time)` | The item stops existing at `time`. A later call replaces the earlier one, and null means no end. Returns false for an unknown item. |
| `load(id, field, time, value, revision)` | A record: from `time` on, the item's own `field` is `value`. Returns whether the record was accepted. |
| `withdraw(id, field, time, revision)` | The vendor takes back its record for this item, field and time. Returns whether the withdrawal was accepted. |
| `value(id, field, time)` | The value of the field at that time, or null if there is none |
| `facts(id, time)` | Every field that has a value at that time, with its value: a map, empty if there are none |
| `find(symbol, time)` | The id of the item that uses the symbol at that time, or null |

## Files

- `catalog`: the calls above
- `item`: one item, its parent and its histories
- `history`: the records of one field of one item
- `fact`: one record as the vendor sent it
- `lifetime`: when an item exists
- `resolver`: works out the value of a field at a time
- `symbols`: finds the item behind a symbol

## Rules

1. **In force.** At any time, an item's own value for a field comes from its record with the latest time that is not
   after the time asked for. A record applies from its own minute on.
2. **Revisions.** There is one record for each item, field and time: the one with the highest revision, whatever order
   the messages arrive in. A message whose revision is not higher than one already accepted for the same item, field and
   time is rejected and changes nothing. This holds for loads and withdrawals alike, and a withdrawal may arrive before
   the record that it takes back.
3. **Null and withdrawn are different.** A record whose value is null says that the item has no value of its own from
   that time on. A withdrawn record counts as never sent, so the record before it stays in force.
4. **Parents.** An item with no value of its own at a time has its parent's value at that same time, and so on upwards.
   The field `symbol` is the exception: it is never taken from a parent.
5. **Lifetime.** An item exists from its start until just before its end. Outside that it has no values and is not
   found. Only the item asked about must exist: a parent's lifetime does not matter to its children.
6. **Symbols.** Symbols are reused over the years. If several items that exist have the same symbol at a time, the one
   whose symbol record in force has the later time uses it. If those times are equal, it is the item added first.
