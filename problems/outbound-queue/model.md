## The bug

Every single comparison in this program is right at the moment it is made. The trouble is that the answer changes as time passes. A heap (`heapq`, `PriorityQueue`) compares messages only when one is added or removed, and the sorted list in C++ only when one is added. Both rely on those answers staying the same. Here a waiting message becomes late without anyone touching it. It should now be at the front, but nothing moves it, so a cancel leaves first.

This also explains the report. On quiet days messages leave before they are late, and a short heap compares almost every pair again on each call. The fault needs a longer queue and long waits, which is a busy morning.

## The fix

Compare only by things that never change: kind, then order of arrival. Handle lateness separately. If any message is late, the oldest one is, and it is also the one that must go first. A map already holds the messages in order of arrival, so `next` takes its first entry if that is late. Otherwise it uses the heap or list as before.

Finding the oldest message is constant time, and a heap step is O(log n). Rebuilding the heap inside every `next` also gives right answers, but costs O(n) for each message sent, and is slowest when the queue is long. In the C++ list `next` is constant time, but `add` walks past every message that goes first. One list per kind would avoid that.

## Traps

- Taking the top off the heap and putting it back only repairs one path through it. The example passes and the fault stays.
- Late means more than `maxWait`, not equal to it.
- In Python and Java, a message can leave through the map while its old entry stays in the heap. Compare the message itself, not its id, because the id may have been used again. In a long overload, clear old entries out when they outnumber the live ones.
- In C++, `std::priority_queue` or `std::set` with an order that changes is undefined behaviour.

A strong candidate says: "The order depends on the clock, but the queue only looks when something is added or removed. I want a fixed order in the queue and a separate rule for late messages."

## The review

Start with trades that are lost or counted wrongly. Try a piece that ends in the middle of a message, followed by one that ends exactly at a newline: the saved text is used twice. Then ask what happens to the messages after a bad one, and try a price such as `-0.25`, where the whole part has lost its sign. Last, do the sum for logging: thousands of lines at 2 ms each do not fit in a second, and this thread must not fall behind.

Say which of these you would block the merge for. The first three corrupt data without any alarm. The fourth cuts the connection on a bad day.
