# Model answer

**One trade is four objects.** The list holds a reference of 8 bytes to a `Trade`. That refers to an int, a float and another int. In CPython every object carries a type and a reference count, and small ones get memory in steps of 16 bytes.

Approximate sizes, measured with the normal build of Python 3.13 on 64-bit Linux:

| Part | Bytes |
|---|---|
| Reference in the list | 8 |
| `Trade` instance | 96 |
| Time: int, 36 rounded up | 48 |
| Price: float, 24 rounded up | 32 |
| Size: int, 28 rounded up | 32 |

That is about 216 bytes, or 2.2 GB. `getsizeof` counts one object, not what it refers to, and for this instance not even the place where its attribute values are kept.

**The dictionary.** Since 3.11, a CPython instance normally keeps its values in a compact form. Python makes a real dictionary only when somebody asks for `__dict__`. That adds memory.

**The choices**, as measured per trade:

- One `dict` per trade: about 310 bytes.
- `__slots__`: about 185. Only the instance shrinks, from 96 to 64. The numbers take 112 as before.
- Tuple: about 185, or 200 on 3.14. A named tuple: about 200. Neither can be changed.
- Three columns in `array` or numpy: about 20, so 200 MB a day.

Python 3.11 needs about 230 for the plain class. Free-threaded builds have other sizes.

**What columns cost.** There is no trade to pass around, and sorting or removing must keep the columns in step. Each single read must turn a packed value into an object, a Python number or a numpy scalar. So do not expect a plain loop to gain: measure it. Types are fixed, so check the largest size. numpy does `traded_value` in compiled loops. The times are sorted, so a binary search finds the range first. For single trades, build a small object from one row.

**A smaller step.** Equal prices can share one float: keep a dictionary from text to float while loading.
