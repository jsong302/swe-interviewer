## The bug

Every single comparison in this program is right at the moment it is made. The trouble is that the answer changes as time passes. A heap (`heapq`, `PriorityQueue`) compares messages only when one is added or removed, and it relies on those answers staying the same afterwards. Here a waiting message becomes late without anyone touching it. It should now be at the front, but it still sits where it was placed, and the heap has no reason to move it. So a cancel at the top leaves first.

This also explains the report. With one or two messages every pair is compared again on almost every call, so the fault hides. It needs a longer queue and long waits, which is a busy morning.

## The fix

Compare only by things that never change: kind, then order of arrival. Handle lateness separately. If any message is late, the oldest one is, and it is also the one that must go first. The map of waiting messages is already in order of arrival, so `next` looks at its first entry and takes it if it is late. Otherwise it uses the heap as before.

Finding the oldest message is constant time, and a heap step is O(log n). Rebuilding the heap inside every `next` also gives right answers, but costs O(n) for each message sent, and it is slowest exactly when the queue is long.

## Traps

- Taking the top off and putting it back only repairs one path through the heap. The example passes and the fault stays.
- Late means more than `maxWait`, not equal to it.
- A message can leave through the map while its old entry stays in the heap. Compare the message itself, not its id, because the id may have been used again.
- Those old entries use memory until they reach the front. In a long overload it is worth clearing them out when they outnumber the live ones.

A strong candidate says: "The order depends on the clock, but the heap only looks when something is added or removed. I want a fixed order in the heap and a separate rule for late messages."

## The review

Start with trades that are lost or counted wrongly. Try a piece that ends in the middle of a message, followed by one that ends exactly at a newline: the saved text is used twice. Then ask what happens to the messages after a bad one, and try a price such as `-0.25`, where the whole part has lost its sign. Last, do the sum for logging: thousands of lines at 2 ms each do not fit in a second, and this thread must not fall behind.

Say which of these you would block the merge for. The first three corrupt data without any alarm. The fourth cuts the connection on a bad day.
