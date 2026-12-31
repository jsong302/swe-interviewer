#include <array>
#include <atomic>
#include <cstddef>

struct Quote {
    long long price = 0;
    long long size = 0;
};

// The feed thread calls push. The strategy thread calls pop. No other thread uses it.
class QuoteQueue {
public:
    bool push(const Quote& quote) {
        const std::size_t tail = tail_.load(std::memory_order_relaxed);
        if (tail - head_.load(std::memory_order_relaxed) == kSlots) return false;
        slots_[tail % kSlots] = quote;
        tail_.store(tail + 1, std::memory_order_relaxed);
        return true;
    }

    bool pop(Quote& quote) {
        const std::size_t head = head_.load(std::memory_order_relaxed);
        if (head == tail_.load(std::memory_order_relaxed)) return false;
        quote = slots_[head % kSlots];
        head_.store(head + 1, std::memory_order_relaxed);
        return true;
    }

private:
    static constexpr std::size_t kSlots = 1024;
    std::array<Quote, kSlots> slots_;
    std::atomic<std::size_t> head_{0};
    std::atomic<std::size_t> tail_{0};
};
