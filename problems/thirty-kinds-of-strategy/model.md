## Short answer

"I would write the new one as an object that receives what it needs: something that sends orders, something that gives prices. A single runner starts and stops it. I would leave the other 30 alone this week, and add tests around the base class."

## Reasons

A subclass depends on more than the public methods of its base. It depends on **which of its methods the base calls, and in what order**. That is seldom written down. So a tidy change in the base can break a class that nobody touched.

If the strategy is given its parts instead, the contract is the few methods of each part. A test can pass in a false order sender. Shared behaviour, such as a check before each order, can be wrapped around the sender for the ten strategies that need it.

## The case against

- More objects must be connected, and a reader follows calls across more files.
- One unusual strategy beside 30 similar ones is a cost in itself. If the 30 stay for years, following the pattern may be kinder.
- Inheritance works well when the base is small, its steps are fixed, and it names the few methods that may be overridden. The same team should own both sides.

A defensible other answer: keep the base class, forbid overriding everything except three documented methods, and run every subclass through one shared set of tests.

## Example

The base class used to call `onStart()` and then load positions. Somebody swaps the two lines. Two strategies opened a connection in `onStart()` that loading needed. Both now fail at the opening, and the change looked harmless.

## Sounds right, is false

- **"If B is a kind of A in plain English, B can extend A."** What counts is whether B keeps every promise that users of A rely on. In Java, `Stack` extends `Vector`, so anybody can insert into the middle of a stack.
- **"Without inheritance, a change in shared code cannot break others."** It can, if a shared part changes its behaviour. There are usually fewer hidden ways.

## Fact and judgement

How overriding works is fact. Whether 30 classes are worth converting is judgement, and depends on how often they change.
