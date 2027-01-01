## Short answer

"I would not approve it for the limiter. I might for the settings, if they are fixed at start-up. One instance is fine. What worries me is that any code can use it without saying so. But 400 lines of passing things along is a real complaint, so I would shorten that in another way."

## Reasons

Two ideas are mixed here. **One instance** is a decision about how many exist. **Global access** is a decision about who can reach it. You can create one limiter at start-up and pass it only to the classes that need it.

The limiter changes with each order. If any code can call it, the signature of a function no longer shows that it uses up a limit. Tests in one process share it, so one test can spoil the next unless somebody resets it.

Settings that never change after start-up do less harm. They cannot be changed behind your back, though tests still need a way to choose them.

## The case against

Six layers that only pass an object along are noise. They may also show that the layers are wrong: perhaps only the bottom one should be built with the limiter. A framework that connects objects at start-up removes the typing, but adds its own rules and start-up errors. In a small tool with one user, a global is often the sensible choice. Loggers are usually accepted as globals because results rarely depend on them.

## Example

A second desk joins with its own limits. With limiters passed in, start-up creates two. With a static call, either each caller says which desk it means, or the call looks it up from the current request. The second is less typing, but hides one more thing that a test must set up.

## Sounds right, is false

- **"A static instance means one for the whole system."** Each process has its own. In Java, two class loaders that each define the class even give two in one process. Four processes with a global limit of 100 can together use 400.
- **"The language creates it safely, so it is safe to use from many threads."** Java does initialise a class safely. That says nothing about what its methods do afterwards.

## Fact and judgement

What tests share, and how many instances exist, are facts. Where the line lies between a logger and a limiter is judgement.
