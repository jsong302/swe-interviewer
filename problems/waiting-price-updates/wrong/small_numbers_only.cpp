// stage: 1
#include <cstddef>
#include <optional>
#include <vector>

class PriceQueue {
public:
    explicit PriceQueue(int capacity) : slots_(static_cast<std::size_t>(capacity)) {}

    bool push(long long price) {
        if (size_ == slots_.size()) return false;
        slots_[slot(size_)] = price;
        ++size_;
        return true;
    }

    std::optional<long long> pop() {
        if (size_ == 0) return std::nullopt;
        const long long price = slots_[oldest_];
        oldest_ = slot(1);
        --size_;
        return price;
    }

    std::optional<long long> ago(int n) const {
        if (static_cast<std::size_t>(n) >= size_) return std::nullopt;
        return slots_[slot(size_ - 1 - static_cast<std::size_t>(n))];
    }

    int size() const { return static_cast<int>(size_); }

private:
    // The slot of the price that has `place` older ones waiting in front of it.
    std::size_t slot(std::size_t place) const { return (oldest_ + place) % slots_.size(); }

    std::vector<int> slots_;
    std::size_t oldest_ = 0;
    std::size_t size_ = 0;
};
