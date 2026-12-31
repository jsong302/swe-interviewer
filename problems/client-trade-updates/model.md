# Model answer

## The bug

`onTrade` makes one update object and stores that same object for every client that had nothing waiting. From then on those clients share it. The next trade is added once for each of them, so each sees it several times. Price is set, not added, so repeating it does no harm. That is why only the volumes are wrong. The excess depends on how many clients share the object and on when each one polls, which is why it looks random, and why one client never shows it.

The fix is to make a new update for each client that needs one. The cost is one small object per waiting client and symbol, which is the state the design already meant to have.

**Traps**

- A shallow copy repairs the total but not the volume per venue, because the copies still share the map inside. In C++ a copy of the update copies the map too, so keeping updates by value is the simplest fix.
- Copying when the update is sent is too late. The number is already wrong.
- Skipping an object that was "just updated" works for two clients and fails when clients that share are not next to each other.

A strong candidate asks what is different when two clients are connected, then lists which objects can be reached from both.

## The change

- **A new id on every attempt.** When the reply is lost, the order may be live. The next attempt looks like a different order to the venue, so the desk can hold two. Choose the id once, before the loop.
- **"Rejected" after silence.** After a lost reply the honest answer is `UNKNOWN`. Saying `REJECTED` frees the risk limit for an order that may be filled.
- **No check against `good_until`.** The waits and lost replies add up to over 200 ms. Check the time before every send.
- **Refusals are repeated.** The catch is too wide. A refusal is an answer, not a failure to get one.
- **Everyone retries together.** The delays are the same in all 300 strategies, so a busy gateway is hit again by the same crowd. Spread the waits at random.

A strong reviewer sorts the failures first: certainly not live, certainly refused, and not known. Each needs its own path. They would also ask for a count of retries and of `UNKNOWN` results, since a rise in either is the first sign of trouble at the gateway.
