# Model answer

**The idea.** For each side, keep one line of orders per price, longest waiting first, and keep the prices sorted. Next to that, keep a table from id to the order. A new order works from the front of the best line. A cancel or a change starts from the id and must never search the line.

**The line is the hard part.** It needs three cheap actions: read the first order, add one at the end, and remove one from anywhere. A plain list or array is good at the first two only. A linked list does all three when the table by id leads straight to the place in it. That is `std::list` with stored iterators in C++, `LinkedHashMap` in Java and `OrderedDict` in Python.

**One side, not two.** Give every price a rank, where the lowest rank trades first. For sells the rank is the price, for buys it is the price with a minus sign. The matching loop then exists once.

**Changes.** A change that keeps its place only lowers a number. Every other change is a cancel followed by a submit, so there is no third path to get wrong.

**Parts.** An order has three sizes: everything left, the visible part, and the most it may show. The visible part limits each trade. When it reaches zero, the order goes to the back of its line with a new part. An ordinary order is one that may show everything, so both kinds use the same code.

**Cost.** With p stored prices, a call that returns k trades costs at most O((k + 1) log p). Leaving the line itself is O(1) on average. Java and C++ remove an empty price at once, so their memory follows the waiting orders. The Python heap keeps an empty price until it becomes the best one. Its cost is therefore an average over many calls, and its memory also grows with prices that were used once and never reached.

**Traps**

- Trading at the price of the new order. The price belongs to the one that waited.
- Comparing the new size with the size at the start instead of what is left now.
- Leaving the old visible part in place when the new size is smaller than it.
- Letting the next part keep its place, or making it wait until the next call. The order that is trading now may reach it.
- Returning only the visible part from `cancel`.
- One recursive call per trade..
- In Python, a plain `dict` also keeps insertion order. But finding its first key steps over the gaps left by removed ones, so a line emptied from the front gets slow.

**Out loud.** A strong candidate says that most orders are cancelled, so removal from the middle decides the design. They also note that after every call the best buy price is below the best sell price, or those orders would have traded.
