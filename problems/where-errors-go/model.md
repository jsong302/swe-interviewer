## Short answer

"I agree with half of it. A refused order is a normal result here, so I would return it with a reason. A lost database connection deep inside is different: nobody nearby can repair it. There I would use an exception and catch it in one place. And I would follow the language: in Go or Rust I would return errors for nearly everything."

## Reasons

Ask **who can do something about it**. If it is the direct caller, and it happens every day, put it in the return type. If it is a layer far outside, passing the error by hand through six functions adds code that only forwards it.

Returned errors show each place that can fail. That makes review easier, above all where a half-finished change must be undone. Exceptions keep the normal path short. In Java and Python they normally bring a record of the calls that led there. A standard C++ exception does not have to, so you may need to add that yourself.

## The case against

Invisible exits are a real problem. A function can leave between reserving a limit and sending the order, and the limit stays reserved. With exceptions, such clean-up must be tied to leaving the scope: `finally`, `with` or a destructor. A team that keeps forgetting this may be better off with the colleague's rule.

## Example

An order is sent and no reply arrives in time. This is neither success nor failure: the exchange may have it. Whatever the style, the result needs a third case, "unknown". What comes next depends on the exchange's rules: ask for the order's status, or send again with the same identifier if the exchange promises to ignore duplicates. Sending a fresh order could buy twice.

## Sounds right, is false

- **"A returned error cannot be ignored."** Go compiles a call whose returned error is dropped. Rust warns about an unused `Result`, and C++ compilers normally do so for `[[nodiscard]]`. A warning is not a refusal.
- **"Exceptions make a program slow."** With the usual C++ compilers, and in Java, code that does not throw usually pays little or nothing. Throwing is the expensive part. In Java much of that is recording the stack. So they suit rare cases and not every tenth order.

## Fact and judgement

What compilers check is fact. Where to draw the line is judgement. Having one line that the whole team knows matters more than its exact position.
