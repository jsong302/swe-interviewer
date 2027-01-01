# Model answer

## Short answer

"It is a good design, but not a law. Which faults do we have today?" The locks may be fine, and I would check three things: is there one lock for everything or one for each company, how long is each held, and do threads wait? If the counts are mostly independent and the locks short, I would keep them. If we often need rules across many companies, one owner becomes attractive, because it can look at everything without locking anything. I would change it for such a reason, not for the principle.

## Why

**What one owner gives.** All changes happen one after another. The code inside is ordinary code, easy to test and to replay from a recorded list of messages. There is no lock to forget.

**What it costs.** Everything waits in one queue. If one message takes long, all wait. A reader that asks by message waits for its turn. So the owner should publish a finished copy from time to time, which readers use without asking. That copy is slightly old, and readers must be able to live with that.

**What locks give.** With one lock for each company, different counts can change at the same time, and a reader gets the newest value directly. A free lock is usually cheap. Waiting for a taken one is not.

**What they cost.** The rule "take this lock first" lives in people's heads. Two locks in different order can block each other for ever. To see ten counts of the same moment, you need all ten locks or another trick.

**Overload.** With messages, decide how long the queue may get, and what happens then: wait, drop or merge. With locks, the callers themselves wait.

## The middle way

Several owners, each with a part of the companies, use more cores. Rules across the parts become hard again. How to weigh all this is judgement.

## An example

Two owners ask each other for something and each waits for the answer. Or both queues are full, and each waits for space in the other. There is no lock anywhere, and everything stands still.

## Sounds right, but false

- "With messages there are no races." Two messages can still arrive in the unlucky order. If you ask for a count and then act on the answer, it may have changed in between.
- "Reading needs no lock, because only writers do harm." In Java and C++, a reader without any protection can see an old value, or a half-finished change. In C++ such a race is undefined behaviour.
