## Short answer

"The colleague is right about some of them. 'Increase the counter' can go. But one sentence has to stay: why we do not simply send again after a timeout. That comes from how the exchange behaves, and a name has no room for the whole reason."

## Reasons

Code shows **what** happens. It can rarely show **why**, what was tried and rejected, or which outside fact it depends on. In this change, somebody who does not know the reason may "simplify" the code and send orders twice.

Comments have a cost too. A compiler cannot tell whether the reason for a business rule is still true. A wrong comment can be worse than none, because people believe it. So each one should be worth keeping up to date.

Before writing one, try a better name, a smaller function or a named constant. `askStatusBeforeResending` carries much of the meaning. Short functions, one level of detail at a time, and the same pattern for the same job also help.

## The case against

Knowledge can live elsewhere. A test named after the rule fails when the rule is broken, and an ordinary comment does not. The change history holds the reason at the time. A team that keeps both well needs few comments. But a test shows that we ask first, and seldom why, and history can be hard to search after files have moved.

Somebody may also reject the colleague's rule completely. The useful part is then to say what the rule tries to prevent: text that repeats the code, and text that nobody updates.

## Example

Worth keeping: "Do not send again on a timeout alone. The exchange may have accepted the order although its reply was lost, and then we would hold it twice. Ask for its status first. See the incident report from March." It gives the reason, the danger and a place to check.

## Sounds right, is false

- **"Good code explains itself."** It can explain what it does. It seldom tells you which incident made it so.
- **"Comments cannot be checked."** Mostly true of free text. But Python's `doctest` and Rust's documentation tests can run examples written in documentation.

## Fact and judgement

That no tool can confirm most written reasons is close to fact. How many comments are too many is judgement. Two people can agree on one question: "What would a newcomer get wrong here?" If the answer is not in the code, write it down.
