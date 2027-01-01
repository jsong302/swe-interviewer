# Model answer

## Short answer

To the head of operations: "I can't tell from this call. We asked, and the line went quiet. The bank may have paid. I am checking whether they have told us in another way, and asking them about this payment by its number. If I simply send it again, we may pay $100,000."

## Why

No answer covers several cases. The request never arrived. It is still being worked on. It was done, and the answer was lost. From outside they look the same. So a timeout is a third result next to yes and no, and the program should store it as such.

**What makes a repeat safe.** We give each payment a number before the first attempt, and every attempt carries the same one. The bank stores the number together with the payment, and answers a repeat with the first result. This must come from the bank. Our side can only use it. Ask how long they remember numbers, and what happens if the first attempt is still running.

**What we store.** The payment, its number and "about to send" go into our database before the call. After a crash, the program finds it and asks.

**"Never heard of it" is not a no.** The request can still be on its way, or in a queue. Sending exactly the same request again is safe while the bank promises that this number is never paid twice. Under a new number it is not.

## The case against repeating by itself

If the bank has no such numbers, a program should not repeat a payment. It compares with the bank's list of payments, and a person decides. Late is annoying. Twice may not come back. That is judgement, and for a harmless read the answer is the opposite.

Repeats also add load. Three attempts at each of three layers can turn one request into 27, just when the other side is struggling. Repeat at one layer, with growing pauses, and stop.

## An example

A service gives each attempt a fresh number. The bank does everything right and pays three times, because it saw three different payments.

## Sounds right, but false

- "It timed out, so it failed." It only means that we stopped waiting.
- "TCP confirms delivery, so we would know." It confirms that the bytes reached the other machine, not that a program acted on them.
