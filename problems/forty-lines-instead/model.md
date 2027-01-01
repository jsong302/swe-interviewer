## Short answer

I like the aim, but I would not run this. An unbroken hash function does not make the scheme around it sound. I would use TLS with both sides showing certificates, and, if a message must stay protected beyond the connection, a standard message code such as HMAC from a well-used library. Then I would spend our effort on what neither does for us: orders that arrive twice, and replacing keys.

## What is fact

- With SHA-256 over the key followed by the message, somebody who sees one message and its hash can extend the message and work out a valid hash for the longer one, without knowing the key. They only need its length, which can be guessed. HMAC does not have this weakness.
- No such hash stops repetition. A recorded order, sent again, still passes the check. The message needs a number or an order id that the receiver checks.
- The hash hides nothing. The order stays readable.
- Both sides hold the same key, so both could have written any message. The scheme cannot prove to a third person who did. A signature made with a private key can, as long as only one side has that key.
- Comparing the hashes with an ordinary early-stopping comparison can reveal, through its timing, how much of a guess was right. Libraries have a function for this, such as `hmac.compare_digest` in Python.

## What is judgement

Tests show that honest messages pass and that the changes we thought of are refused. An attacker looks for the others. That is why I trust a scheme that many specialists have tried to break for years more than one that we find readable.

## The case against

Libraries have had serious holes, and each one must be kept up to date. TLS protects one connection. If a server in between ends it and opens another, that server can read and change the messages. If a partner's fixed protocol demands a special scheme, we may have to build it. Then we use standard parts from a library, and ask an outside specialist to review how we join them.

## An example

An order to sell 500 shares is recorded and sent three more times. Each hash is correct. We have sold 2,000 shares, and nothing was "broken".

## What sounds right and is false

- "If it is encrypted, nobody can change it." Some kinds of encryption let an attacker change bits that they cannot read, and the receiver does not notice.
- "Keeping our method secret makes it safer." It mostly keeps away the people who would have told us about the mistake.
