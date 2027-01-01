## Short answer

I would not make it a rule for all work. I would make a smaller one: every fix for a reported fault starts with a test that fails because of it, and every change arrives in review together with its tests. When to write the other tests is up to each person. We look again after two months. A lead who chooses the full rule can defend that too, if they say what it is for and where it does not apply.

## Reasons for writing the test first

- A test that you saw fail can fail. One written afterwards may check nothing, and nobody notices, because it is green. This is a fact, and the strongest argument. You can also get it later, by breaking the code on purpose.
- You use the code before it exists, so awkward calls show early.
- The tests are more likely to be written at all. What is left for the end is easily dropped.

## The case against

- While you are still finding out what to build, the tests describe a guess and are thrown away with it.
- Some results are hard to state beforehand: a layout, a speed, a research model.
- Tests written in tiny steps can tie themselves to today's structure, with a stand-in for every small class. Then a harmless tidy-up can break many of them.
- A rule that is hard to check can become a pretence. In review, both orders usually look the same.

Which side weighs more is judgement. Published experiments on writing tests first disagree with each other, and many of them used small tasks, so nobody should claim that the matter is proven.

## An example

Clients report that an order cancelled during start-up stays open. I write a test that starts the service, cancels early and checks the state. It fails, and I check that it fails because the order stays open, in the same sequence that the clients saw. Then I look for the cause. Here the order is worth a lot. For a one-day trial of a new message format, I would write the tests once we decide to keep it.

## What sounds right and is false

- "With tests first, you need no other tests." The author of both can misunderstand the task in both.
- "Tests written afterwards are worthless." They can protect later changes just as well, if they check the right things.
