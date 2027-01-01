#include <atomic>
#include <condition_variable>
#include <deque>
#include <mutex>
#include <optional>

struct Fill {
    long long orderId;
    long long size;
};

class FillQueue {
public:
    void push(Fill fill) {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            fills_.push_back(fill);
        }
        ready_.notify_one();
    }

    // Waits for a fill. An empty answer means that the day is over.
    std::optional<Fill> next() {
        std::unique_lock<std::mutex> lock(mutex_);
        if (fills_.empty() && !stopped_) ready_.wait(lock);
        if (stopped_) return std::nullopt;
        Fill fill = fills_.front();
        fills_.pop_front();
        return fill;
    }

    void stop() {
        stopped_ = true;
        ready_.notify_all();
    }

private:
    std::mutex mutex_;
    std::condition_variable ready_;
    std::deque<Fill> fills_;
    std::atomic<bool> stopped_{false};
};
