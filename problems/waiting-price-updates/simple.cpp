// Only checks the answers: it uses what the question forbids the candidate to use.
#include <deque>
#include <optional>

class PriceQueue {
public:
    explicit PriceQueue(int capacity) : capacity_(capacity) {}

    bool push(long long price) {
        if (size() == capacity_) return false;
        waiting_.push_front(price);
        return true;
    }

    std::optional<long long> pop() {
        if (waiting_.empty()) return std::nullopt;
        const long long price = waiting_.back();
        waiting_.pop_back();
        return price;
    }

    std::optional<long long> ago(int n) const {
        if (n >= size()) return std::nullopt;
        return waiting_[n];
    }

    int size() const { return static_cast<int>(waiting_.size()); }

private:
    int capacity_;
    std::deque<long long> waiting_;
};
