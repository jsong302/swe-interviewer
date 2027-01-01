## Short answer

To operations I would say: "The program is slow to change because nobody can tell quickly whether a change broke something. I want to repair that first. In two months, we will compare the results for every client automatically, and small changes should take days. Then we replace the worst parts one at a time, while it keeps running. A new program would probably take a year or more, you might get nothing before the end, and it could miss rules that nobody has written down."

## Reasons

- **Fact:** until a new program takes over, somebody has to look after the old one. A rule that changes meanwhile may have to be built and checked twice.
- **Fact:** what the program does today depends on its code, its settings and its data, and nobody may have written all of it down. Some of it may be mistakes that clients have come to rely on.
- **Judgement:** the fear comes from missing checks more than from ugly code. Saved inputs and results of real days give those checks, even for code that nobody understands yet.
- **Judgement:** replacing it in parts lets us stop after any part and keep what we have gained.

## The case against

Step by step can go on for ever. Two styles live side by side, and the best people grow tired of it. Writing a new one is right when the old one cannot be kept alive: a language or machine that is no longer supported, a structure that rules out something the firm must have, or a job so small that the whole can be written and compared in a few weeks. It is also right when most of what the old one does is no longer needed.

## An example

We store the inputs and results of 60 days, month ends included. Every change must reproduce them, or explain each difference. In the first week one client differs by four pence, because the old code rounds twice. We do not "correct" it quietly. Operations decides, as it changes a bill.

## What sounds right and is false

- "We know what it does, so a new one is only typing." If that were so, changes would hardly take three weeks.
- "Old code is bad code." It has survived 15 years of odd cases. Its age alone does not say whether it is right.
- "The second version will be clean." It starts clean. Many of the odd cases that made the first one ugly still have to go in.
