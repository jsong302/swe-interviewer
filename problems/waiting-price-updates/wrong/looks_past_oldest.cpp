// stage: 1
#include <cstddef>
#include <optional>
#include <vector>

class PriceQueue {
public:
    explicit PriceQueue(int capacity) : slots_(capacity) {}

    bool push(long long price) {
        if (size_ == slots_.size()) return false;
        slots_[next_] = price;
        next_ = (next_ + 1) % slots_.size();
        ++size_;
        return true;
    }

    std::optional<long long> pop() {
        if (size_ == 0) return std::nullopt;
        const long long price = slots_[(next_ + slots_.size() - size_) % slots_.size()];
        --size_;
        return price;
    }

    std::optional<long long> ago(int n) const {
        if (static_cast<std::size_t>(n) >= slots_.size()) return std::nullopt;
        return slots_[(next_ + slots_.size() - 1 - n) % slots_.size()];
    }

    int size() const { return static_cast<int>(size_); }

private:
    std::vector<long long> slots_;
    std::size_t next_ = 0;
    std::size_t size_ = 0;
};
