## Short answer

I would spend the first day on the three faults, not on the last 10% of the lines. For each one I ask what kind of test could have failed. Often the answer is a test of several real parts together, because the faults sat between them. I would add a few of those around sending orders and limits, and strengthen the small tests where the rules are complicated.

## What is fact

- Line coverage says that a line ran in a test. It does not say that the test checked the result.
- Even 100% of the lines leaves values and combinations untried. One test with `b = 2` covers the whole of `a / b`, and never tries zero.
- A stand-in for another system repeats what its author believes about that system. Where the belief is wrong, a test can pass although production fails, or fail although all is well.

## What is judgement

- Small tests suit rules with many cases: limits, rounding, order states. They are quick and point to the fault.
- Tests of real parts together suit settings, database queries, message formats and start-up. A few through the whole program are enough for the paths that lose money.
- I would leave alone plain pass-through code, and old code that nobody changes and that fails loudly.
- Deleting tests that break with every harmless change is a good use of some of the time.

## The case against

Tests of larger parts are slower, and a failure takes longer to explain. If they fail at random, people stop believing them. If the three faults were all wrong calculations inside one function, more small tests, with better chosen values, are the right answer. And some faults are found more cheaply by watching production closely than by any test.

## An example

The code sends prices in pence. The exchange expects pounds. The sender's tests use a stand-in that accepts pence, so all of them pass. The exchange may accept such an order, because 200 is a valid price too. So the useful test sends an order at £2 to the exchange's test system and checks that the confirmation says £2.

## What sounds right and is false

- "90% coverage means that 10% of the faults can get through." The two numbers are not connected in this way.
- "If every part is tested, the whole works." Each part can keep its own promise while two parts disagree about what the promise is.
