## Short answer

"Having no price yet is normal every morning, so I would not throw. I would return a type that says 'maybe a price', so the caller sees the case in the signature. I would never return 0. An unknown symbol is different: that is probably a mistake, and there I would fail loudly."

## Reasons

Compare what happens when the caller forgets:

- **0** looks like a price. It can go into an average or a total, and the result is wrong without an error.
- **Null** usually fails, but often far from the cause. A Java return type such as `Double` does not by itself show that it can happen. Null is a better answer where the type shows it and a tool checks it: Kotlin's `Double?`, Python's `float | None` in code with type hints that mypy checks, or nullness annotations in Java.
- **An exception** cannot be mistaken for a price. But each caller that expects the case every morning must write a handler, and a loop over 500 stocks may stop at the first one.
- **An optional type** (`Optional`, `std::optional`) makes the case visible. Callers can still unwrap it without looking.

## The case against

An optional makes each call longer. In Java it can also cost an allocation in very busy code. If nearly every caller can do nothing without a price, an exception keeps them short. Some libraries offer two functions: one that throws and one that does not.

For other questions the empty answer is natural. All trades of today: an empty list. The shares in an account that started empty and had no trades or transfers: 0, and that is true.

## Example

A report values 1,000 shares of a stock that has not traded. With 0, the holding is worth nothing, and the desk seems to have lost money overnight.

## Sounds right, is false

- **"With an optional, a missing value cannot crash the program."** In Java, `get()` on an empty `Optional` throws. In C++20, `*` on an empty `std::optional` is undefined behaviour, while `value()` throws.
- **"Use -1, a price is never negative."** US crude oil futures traded below zero in April 2020, and the difference between two prices is often negative.

## Fact and judgement

What each type does when empty is fact. Whether callers should be slowed down by a visible case is judgement. With 40 programs already in place, a second function beside the old one is often the better step.
