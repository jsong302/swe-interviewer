## Questions worth asking

What exactly counts as exposure? Which limits span both buildings? What happens to open orders when a connection drops? What must survive a crash? The key answers: the firm limit may never be passed, the buildings are 400 µs apart, and an order needs a lasting record before it leaves.

## Numbers

- The budget is 25 µs and a trip to the other building is 400 µs: 16 times too slow. The firm limit must be decided locally.
- Building A peaks at 42,000 messages a second, or 23.8 µs each. A check plus reading and writing is about 5 µs, so one thread copes.
- The path is 2 in + 1 check + 8 to a second machine + 2 out = 13 µs.
- At the peak, A adds 4,200 orders × $10,000 = $42 million of exposure a second, before cancels give any back.
- Records come to about 35 GB a day and 62 TB over seven years.

## Design

**One group of three machines per building.** One leads. A single thread takes messages in order and holds all limits for that building in memory. For each new order it computes the worst case for that instrument (the position if every open buy filled, or if every open sell filled, whichever is larger) and refuses the order if the strategy or building would go over. Otherwise it reserves the exposure in the same step.

**Record, then send.** The leader sends the decision to both followers and transmits the order once one has it, so two of three machines hold the record. Other messages are handled during the wait. Files are written and archived in the background.

**Shares of the firm limit.** A small ledger holds what each building may use: say A $260 million, B $140 million and $100 million unassigned, which is $500 million. Each building runs inside its own share and asks for more in the background when its spare gets low. A building gives share back by lowering its own limit first and then telling the ledger. So the sum is never above $500 million, even halfway through a change. The ledger has three copies: one in each building and one elsewhere. Requests carry ids, so a repeat is harmless.

A's $50 million of spare lasts 1.2 s at the full peak with nothing cancelled. Topping up takes a few milliseconds, so the ledger can lose a machine and recover in under a second without refusals.

**Releasing exposure.** Only when the exchange confirms a cancel, a rejection or a smaller size. A cancel that was only sent proves nothing. A fill moves exposure from "open" to "held".

## What breaks

- **The leader dies after recording an order.** Nobody knows if it was sent. The new leader keeps it reserved, logs in, reads the messages it missed, and asks for the status of anything still unclear. It never resends blindly. A strategy that repeats its request uses the same id and gets the recorded outcome.
- **The leader was only paused.** Two of the three machines must agree on a new leader, which starts from the most complete record. After that they refuse the old leader's records, so it cannot start new orders and closes its exchange connections. It might still send one that was already recorded, but the exchange refuses the new login until the old connection is gone. Whatever slipped out is therefore visible when the new leader checks. The 1 second heartbeat limit leaves time inside the 5 seconds.
- **A building is cut off.** Its share stays counted, because its orders may still be filling. Never reclaim it on a timer. The other building carries on with its own share and what is unassigned.
- **The ledger is down.** Buildings keep trading inside their shares. When one runs out it refuses orders that add exposure. Cancels, and orders that only reduce, always pass.

## Alternatives rejected

- **One central checker.** Simplest to prove correct, but it adds 400 µs to one building and stops both if it fails.
- **Trade first, add up afterwards.** Fast, but it can pass the limit, which is the one thing we were told never to do.
- **A fixed half each.** No ledger, but A normally uses $210 million, so $250 million leaves less than one second of peak.
- **Local disk only.** The record would be stuck on a dead machine for just the orders we need to know about.
- **A thread per strategy.** All of them must update the building's total, so they would queue on that anyway. One thread uses about a fifth of its time at the peak.

The honest cost: A may refuse an order while B has room. With $100 million unassigned, this should happen only close to the real limit.
