## The bug

While the client rests, an attempt ends with the same error as a real failure. `price` cannot tell them apart, so it counts both. But once the limit is reached, every counted failure sets a new end for the pause. So each attempt that was **never sent** moves the end of the pause further away.

A shop with few customers has a gap longer than the pause, and recovers. In a busy shop some customer always asks before the pause is over, so it never ends. At night the customers stay away, and it recovers.

The fix is to count where the service is really asked: in `_ask` / `ask`, around the call to the service. An attempt during the pause then changes nothing.

## Traps

- Starting a pause only when the count is exactly at the limit ends the endless rest. But then a failure right after a pause no longer starts the next one, and the client keeps asking a service that is down.
- Setting the count back to 0 when the pause ends has a similar fault: the service must fail `maxFailures` times again before it is left alone.
- Returning at once while the client rests changes the rules. A call that starts just before the end of the pause can still succeed with a later attempt.
- A shorter pause only makes the fault rarer.

A strong candidate says: "What is different between the shops is how often they ask. So asking itself must keep the client resting." They also mention that shops which fail together will come back together, and that a random part in the waits and the pause spreads them.

## The change

Take one notice and ask at each line: what if it stops here?

- **The id is remembered first, the payment stored later.** If the database is away in between, the repeat is thrown away as known, and the money is lost. Changing the order of the two lines is not enough: a crash between them counts the payment twice.
- **The memory of one copy is not shared.** A repeat can reach another copy, or arrive after a restart. The id has to be in the database, with a rule that it can exist only once.
- **200 for an order that is not there yet.** This is a promise that we have the payment. Any other answer makes the card company try again.
- **The mail holds up the answer.** One busy mail server makes stored notices look failed. After an hour without a 200 in time, the card company stops sending.

One transaction solves most of it: store the id, the payment and the receipt to be sent, or nothing at all. A separate job sends the receipts. Then it no longer matters how often or where a notice arrives.

The first three lose or invent money and block the merge. The fourth can cut off all notices.
