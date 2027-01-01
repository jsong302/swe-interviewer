# Model answer

**The idea.** An object that sits in a class and has `__get__` or `__set__` is called a descriptor. When Python reads `order.size`, it finds our object in the class and calls its `__get__(order, Order)`. An assignment calls `__set__(order, value)`. Properties work in the same way.

**The name.** When the class is created, Python calls `__set_name__` on each such object, with the class and the name it was given there: `"size"` for one, `"price"` for another.

**Where the value lives.** All orders share one `Checked` object for each field. A value stored there belongs to everybody. Store it on the order, under a name such as `_size`. Then it goes away with the order. The class must then not use `_size` for anything else.

The name `size` itself avoids that, if you write to `instance.__dict__` directly. A descriptor with `__set__` takes precedence over the object's own dictionary, so reads still go through `__get__`. With `setattr(instance, "size", value)` it would call itself until a `RecursionError`.

**What goes wrong**

- A dictionary on the `Checked` object, with the order as the key. It keeps every order alive. It also fails for a class that defines only `__eq__`, because such objects cannot be keys. A `WeakKeyDictionary` cures only the first.
- A dictionary with `id(order)` as the key. When an order is gone, a new one can get the same id, and with it the old values.
- Storing first and checking afterwards. The order then keeps the value that was refused.
- A plain lookup in `__dict__`. It raises `KeyError` for a field never set, and `hasattr` and `getattr` with a default only understand `AttributeError`.

**Reading on the class.** For `Order.size`, `instance` is `None`. It is the custom to return the descriptor itself.

**The cost.** Each access now runs a Python function. A test on CPython 3.11 to 3.14 took 7 to 11 times as long as with a plain attribute. That is fine where data enters the system, but not in the busiest loop.

**Worth saying out loud.** "One checker, many orders, so the value must not live on the checker."
