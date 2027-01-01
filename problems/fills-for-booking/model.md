# Model answer

**The crash.** Being woken only means "look again". Two things can go wrong.

- *Another thread was faster.* `push` adds a fill and wakes thread A. Before A has the mutex again, thread B calls `next`, finds the fill and takes it. Then A continues with an empty queue.
- *Nobody called.* The standard allows `wait` to return without any notification. This is a spurious wake-up.

In both cases `if` does not check again. `front` on an empty deque is undefined behaviour: a crash, or a fill that makes no sense.

**The thread that never ends.** `wait` releases the mutex and starts waiting as one step, as seen by any thread that takes the mutex. `stop` does not take it. So this order is possible:

1. The booking thread holds the mutex, sees an empty queue and `stopped_ == false`.
2. `stop` sets the flag and notifies. Nobody is waiting yet, and a notification is not stored.
3. The booking thread starts to wait. No other notification will come.

The atomic flag prevents a data race, but not the gap between checking and waiting. Taking the same mutex in `stop` does.

**The change.**

```cpp
void stop() {
    {
        std::lock_guard<std::mutex> lock(mutex_);
        stopped_ = true;
    }
    ready_.notify_all();
}
// in next:
ready_.wait(lock, [this] { return stopped_ || !fills_.empty(); });
if (fills_.empty()) return std::nullopt;
```

Now `stop` must come before the check, or after the wait has begun. Either way the thread sees it. The flag can be a plain `bool`.

The last line cures one more fault. The old code returned at once when it was stopped, and lost the fills still in the queue.

**A time limit on the wait** is no cure. With the old `if`, it even adds a third way to reach `front` on an empty queue: the time runs out. In a loop that checks again it is safe, but a lost notification then still costs a delay.

**Testing.** A stress test that starts and stops thousands of times helps. So does a short sleep between the check and the wait. ThreadSanitizer finds data races, not this.
