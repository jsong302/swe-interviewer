# Model answer

Java makes two separate decisions. The **compiler** chooses a signature, using only the declared types. At run time the **object** decides whose version of that signature runs.

- `router.send(first)`: `first` is declared as `Order`, so the compiler chooses `send(Order)`. The router is a `Backup`, which overrides it. `name()` is also decided by the object: `C limit`.
- `router.send(new Limit())`: `send(Limit)` fits better. `Backup` does not override it, so the version in `Router` runs: `B limit`.
- `router.send(new Market())`: `router` is declared as `Router`, so `send(Market)` in `Backup` is not a candidate. The compiler chooses `send(Order)`: `C market`.
- `router.send(null)`: both parameters accept `null`. `Limit` is the more specific type, so `B nothing`. If `router` were declared as `Backup`, `Limit` and `Market` would both fit equally well, and the call would not compile.

**The last line** is `long Integer long Object`. The compiler searches in rounds: first without boxing, then with boxing, then with variable arguments.

- `count(5)`: an `int` widens to `long` in the first round, so `Integer` is never tried.
- `count(lots)`: an `Integer` fits `Integer` and `Object`, and `Integer` is more specific.
- `count('5')`: a `char` is a number and widens to `long`.
- `count(2.5)`: a `double` does not fit `long`. In the second round it becomes a `Double`, which fits only `Object`.

**In production.** The second and third calls are the dangerous ones. The backup was meant to handle all orders, but limit orders still go through the old code, and its own method for market orders is never used through the base type. Nothing fails and nothing is logged.

**How to avoid it.** Do not overload on types that extend each other. Use different names, or one `send(Order)` that asks the order for what it needs. Put `@Override` on every method that is meant to replace another. The compiler then refuses it if it replaces nothing.
