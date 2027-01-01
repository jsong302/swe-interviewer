## Short answer

For the orders I agree: TCP, plus our own order ids and confirmations. For the prices I would consider UDP sent once to all 40 (multicast), with numbered messages, so that a program can notice a gap and ask for the missing part. If the volume is small and a short delay does no harm, TCP for both is simpler, and good enough.

## What is fact

- TCP delivers the bytes in order and without gaps, for as long as the connection holds. A successful `send` means that the local system took some or all of the bytes, and returns how many. It does not mean that the other program has read them.
- If the connection breaks, TCP does not tell the sender how much the other program processed.
- After a loss, everything behind the gap waits until it is filled. When Linux has to rely on its retransmission timer, it waits at least 200 ms by default. Many losses are repaired sooner by other means.
- With UDP, messages can be lost, repeated or overtake each other, and a slow reader's buffer can overflow. UDP does not tell the sender.
- TCP has two ends, so 40 programs mean 40 connections and 40 copies. If one program stops reading, the server must wait, store or disconnect.

## What is judgement

If each price replaces the one before, a late price is worth little. An order can become worthless too, but we still need to know what happened to it. Whether that is worth a second protocol depends on volume, the cost of a delay, and the team's skill with multicast.

## The case against UDP

If every update matters, you must build repair and a way for late joiners to start. Not every gap is a loss, and a lost last message leaves no gap, so the server should repeat its latest number regularly. Multicast needs a network set up for it, and is generally not available over the internet.

## An example

A program sends "buy 100" and the connection breaks. If it simply sends again, it may buy 200. So each order carries its own id, and the server saves both to disk in one step. After reconnecting, the program sends the same id. The server either finds the order and reports what became of it, or handles it now, if it is still wanted.

## What sounds right and is false

- "TCP guarantees delivery." Not through a broken line, and not as far as the other program's logic.
- "UDP is always faster." On a quiet network, a small message often takes about as long either way. The gains come mostly with loss and many receivers.
