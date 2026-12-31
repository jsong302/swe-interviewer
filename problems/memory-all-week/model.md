# Model answer

**What `del` does.** It removes one reference, the one in `book`. The normal build of CPython frees an object as soon as its last reference goes. The local variable `order` is one more, and it goes when `on_fill` returns. Two others can remain.

**The cache.** `lru_cache` wraps the function once, in the class, so all orders share one cache. Its keys contain the arguments, and `self` is one of them. With `maxsize=None` nothing is ever dropped. Every order that was valued stays for the life of the process, with its fills and one entry for each price.

**The cycle.** The order's list refers to each fill, and each fill refers back to the order. Their counts never reach zero, even without the cache. The cyclic garbage collector finds such groups, but later, and at the cost of a pause. It cannot free anything that the cache still reaches.

**Proof.** In the running service, count the objects in `gc.get_objects()` by type and compare the `Order` count with `len(book)`. This is slow on a large heap. `Order.value_at.cache_info()` shows the size of the cache. `gc.get_referrers` shows what holds one finished order. In a test, compare two `tracemalloc` snapshots.

**Changes.** Remove the cache: one multiplication is not worth remembering. Drop `Fill.order`, or make it a weak reference, so that a finished order is freed at once. A size limit alone would bound the leak, but would still hold old orders. Freed memory does not always return to the operating system, so judge by whether growth stops.

**Smaller orders.** `__slots__` stores the listed attributes in fixed places instead of a dictionary for each instance. You give up adding other attributes, and weak references unless you list `__weakref__`. Every parent class needs `__slots__` too, or the dictionary returns. Avoid an empty list in each order. For millions of rows, columns in arrays are smaller still, but no longer objects.

`__slots__` does not cure the leak. It only makes it slower.
