// stage: 2
// Keeps the keys in a list in order of use, and searches the list at every use.
#include <algorithm>
#include <limits>
#include <list>
#include <set>
#include <unordered_map>
#include <utility>

class ResultStore {
public:
    explicit ResultStore(long long limit) : limit_(limit) {}

    int get(int key) {
        const auto found = entries_.find(key);
        if (found == entries_.end()) return -1;
        order_.erase(std::find(order_.begin(), order_.end(), key));
        order_.push_back(key);
        return found->second.value;
    }

    void put(int key, int value) { putUntil(key, value, std::numeric_limits<long long>::max()); }

    void putUntil(int key, int value, long long until) {
        forget(key);
        if (until <= now_) return;
        if (used() == limit_) forget(order_.front());
        entries_[key] = {value, until};
        order_.push_back(key);
        ends_.emplace(until, key);
    }

    void setTime(long long now) {
        now_ = now;
        while (!ends_.empty() && ends_.begin()->first <= now) forget(ends_.begin()->second);
    }

    long long used() const { return static_cast<long long>(entries_.size()); }

private:
    struct Entry {
        int value;
        long long until;
    };

    void forget(int key) {
        const auto found = entries_.find(key);
        if (found == entries_.end()) return;
        ends_.erase({found->second.until, key});
        entries_.erase(found);
        order_.erase(std::find(order_.begin(), order_.end(), key));
    }

    long long limit_, now_ = 0;
    std::unordered_map<int, Entry> entries_;
    std::list<int> order_;
    std::set<std::pair<long long, int>> ends_;
};
