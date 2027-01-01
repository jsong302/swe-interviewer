## Short answer

"I would be strict about what I use and relaxed about what I do not. An extra column is ignored and counted. A row with a code I do not know is set aside, and that instrument cannot be traded until a person looks. If the file as a whole looks wrong, I refuse it. Nothing is skipped silently."

## Reasons

Surprises differ:

- **Something new that we do not use**, such as an extra column. Refusing it turns a harmless improvement by the sender into a fault for us.
- **A value we use but do not understand.** Guessing is dangerous. If the rows do not depend on each other, leaving one out costs one instrument.
- **A file that is wrong as a whole**: cut off, yesterday's date, half the rows. Each row may be perfect, so this needs its own check.

Each needs a count, an alert and a name to call. The person on duty needs a prepared choice, such as using yesterday's list for a few named instruments.

## The case against

Partly loaded data is a state of its own. If another program assumes that the list is complete, a missing row can do more harm than a late start. Where everything must balance, as in payments, refusing the whole file can be right. Strict rules are also simpler to explain and to test.

## Example

The step between allowed prices is blank for one stock. A relaxed loader reads it as 0. The next calculation may divide by it, or produce prices that the exchange refuses. Setting the row aside would have cost one stock for a morning.

## Sounds right, is false

- **"Accepting more is always better for working together."** Senders may come to rely on what you tolerate. Becoming stricter later then means finding them and agreeing on a date. When two programs repair the same bad input in different ways, that can even be a security hole: this happens with web requests read by a proxy and by the server behind it.
- **"It matches the schema, so it is right."** A price ten times too high has the right type.

## Fact and judgement

Some formats settle part of this. Protocol Buffers, for example, is designed so that a program can read a binary message with fields it does not know. Whether it also keeps them depends on the language and settings. Which rows a desk can live without is judgement, and the desk should take part in it.
