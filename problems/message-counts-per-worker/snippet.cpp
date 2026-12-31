#include <atomic>
#include <cstddef>
#include <cstdint>
#include <vector>

struct WorkerCounts {
    std::atomic<std::uint64_t> messages{0};
    std::atomic<std::uint64_t> bytes{0};
};

class FeedCounts {
public:
    explicit FeedCounts(std::size_t workers) : counts_(workers) {}

    // Each worker thread passes its own number, from 0 to workers - 1.
    void onMessage(std::size_t worker, std::size_t size) {
        counts_[worker].messages.fetch_add(1, std::memory_order_relaxed);
        counts_[worker].bytes.fetch_add(size, std::memory_order_relaxed);
    }

    // The monitoring thread calls this once a second.
    std::uint64_t messages() const {
        std::uint64_t total = 0;
        for (const WorkerCounts& c : counts_) total += c.messages.load(std::memory_order_relaxed);
        return total;
    }

private:
    std::vector<WorkerCounts> counts_;
};
