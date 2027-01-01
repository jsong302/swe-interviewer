## Short answer

"It helps, but it is not enough. Each account would be consistent in itself. The report could still read the first one before a trade and the last one after it. It needs all 20,000 as they were at one moment. Unchanging objects make that cheaper, because copying the references is then enough."

## Reasons

The report takes time. While it reads, trades change accounts behind it and ahead of it. The sum mixes moments, so it may never have been true.

What it needs is a **fixed view of the whole set**. Some ways:

- One thread applies all trades and, between two of them, makes a copy of the list for the report.
- A lock is held by each trade for its whole update, and by the report while it copies.
- A special map shares unchanged parts between versions, and each trade publishes one new version.

If account objects can change, the copy must include their contents. If they cannot, references will do.

## What it costs

- New objects: up to two for each trade, 100,000 a second. At about 50 bytes that is 5 MB a second, small for most programs, though very fast trading code often avoids even this.
- Copying the list for each report: 20,000 references of 8 bytes, 160 KB. Cheap, once a second.
- Copying the list for **each trade**: 50,000 × 160 KB is 8 GB a second. Too much.

## The case against

A lock with plain changeable objects may be the smallest fix. If the report holds it only while it copies, trades wait briefly. Unchanging objects also create a new trap: somebody keeps an old one and believes it is current. The report will usually be slightly old, and should show its time.

## Example

One trade moves 1,000 shares from account A to account B. The report reads A before the move and B after it. The shares are counted twice.

## Sounds right, is false

- **"Unchanging objects remove all races."** Two threads can read the same old account, each create a new one, and one trade is lost. Replacing the reference still needs care.
- **"A read-only wrapper is enough."** In Java, `Collections.unmodifiableList` is a view: changes to the list behind it show through. `List.copyOf` does not have that problem. A `record` protects its fields, not a list that a field points to.

## Fact and judgement

The mixing of moments and the arithmetic are facts, given the sizes assumed here. Which fix is simplest to live with is judgement.
