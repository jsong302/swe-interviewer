# Model answer

**Line 1: `true true`.** Both sides of `==` are `Integer`, so it compares references. Boxing a constant from -128 to 127 always gives the same object, so the answer is true here. Outside that range the language promises nothing. With 1000, a usual Java prints false, and a start option can make the shared range larger.

**Line 2: `true false`.** One side of `==` is an `int`, so the `Long` is unboxed and two numbers are compared. `equals` takes an object, so 100 becomes an `Integer`. `Long.equals` is false for anything that is not a `Long`.

**Line 3: `ana null`.** `Map.get` accepts any object. An `Integer` never equals a `Long` key, so the lookup finds nothing, and the compiler does not complain.

**Line 4: `true true`.** `first + second` is an `int`, so `total` is unboxed for `==`. This holds for every value. For `equals` the sum is boxed to an `Integer`, the same class as `total`.

**Line 5: `true false true`.** `DESK` is a constant, so the compiler works out `DESK + 1`, and equal constant strings are one shared object. `desk` is an ordinary variable. `desk + 1` is built at run time as a new object with the same text.

**In production.** This is a fault that hides in tests. Test accounts have small numbers, real ones do not, and `==` starts to fail for some clients only. Text decoded from a message is usually a new object as well, so `==` on it can fail although the same test with literals passed.

**How to avoid it.** Use `equals` or `Objects.equals` for objects. Keep ids as `long`, or give them their own type, such as `record AccountId(long value)`, so that a wrong lookup stands out. Static checks such as Error Prone or the inspections of an IDE find both faults. On a hot path, a map with primitive keys also saves the boxing.
