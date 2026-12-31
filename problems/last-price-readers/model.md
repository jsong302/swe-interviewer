# Model answer

**The idea.** Keep an array with `capacity` places and a count of all items ever added. Item number `n` goes to place `n % capacity`, so a new item replaces the oldest one without moving anything. The items still there are the last `capacity` numbers, or all of them if fewer were added. A reader needs only the number of its next item.

**Three parts of the contract.**

- The position belongs to the reader. If it is a field of `LastItems`, two readers disturb each other, and so does a `for` loop inside another one.
- `hasNext` only answers a question. Callers may ask ten times, or never. So `next` makes its own check and does not rely on it.
- After the last item, `next` throws `NoSuchElementException`. Without the check, a reader would go round and show old prices as if they were new. To return `null` would be as bad, because `null` is a real item.

**About the types.** Java cannot create an array of `T`, because the type is not known at run time. So the class stores `Object[]` and casts on the way out. The cast is safe because only `add(T)` puts anything in and the array never leaves the class. An `ArrayList<T>` avoids the cast.

**Adding while somebody reads.** The task rules it out, but the question will come. The collections in `java.util` usually notice it and throw `ConcurrentModificationException`. Here, a reader can remember the count when it starts and compare it in `next`. The other choices are to copy the items for each reader, or to skip what was overwritten and say so. With two threads, none of this is enough without a lock or a copy that is published safely.

**Cost.** `add` and `next` take constant time. Each loop creates one small object, which often costs nothing after the compiler has optimised it. On a hot path, offer a method that takes a function for each item, or access by index.

**What to test.** Empty, exactly full, one more than full, `null` items, and two readers in turn.
