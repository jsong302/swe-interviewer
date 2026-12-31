// stage: 2
// The end of a value that was replaced later removes the new value.
#include <iterator>
#include <limits>
#include <list>
#include <set>
#include <unordered_map>
#include <utility>
#include <vector>

class ResultStore {
public:
    explicit ResultStore(long long limit) : limit_(limit) {}

    int get(int key) {
        const auto found = byKey_.find(key);
        if (found == byKey_.end()) return -1;
        entries_.splice(entries_.end(), entries_, found->second);
        return found->second->value;
    }

    void put(int key, int value) { putSized(key, value, 1, never); }

    void putUntil(int key, int value, long long until) { putSized(key, value, 1, until); }

    std::vector<int> putSized(int key, int value, long long size, long long until) {
        if (const auto old = byKey_.find(key); old != byKey_.end()) remove(old->second);
        std::vector<int> forgotten;
        if (until <= now_ || size > limit_) return forgotten;
        while (used_ + size > limit_) {
            forgotten.push_back(entries_.front().key);
            remove(entries_.begin());
        }
        entries_.push_back({key, value, size, until});
        byKey_[key] = std::prev(entries_.end());
        byEnd_.emplace(until, key);
        used_ += size;
        return forgotten;
    }

    void setTime(long long now) {
        now_ = now;
        while (!byEnd_.empty() && byEnd_.begin()->first <= now) {
            const auto found = byKey_.find(byEnd_.begin()->second);
            if (found != byKey_.end()) remove(found->second);
            byEnd_.erase(byEnd_.begin());
        }
    }

    long long used() const { return used_; }

private:
    static constexpr long long never = std::numeric_limits<long long>::max();

    struct Entry {
        int key, value;
        long long size, until;
    };
    using Entries = std::list<Entry>;

    /** Takes an entry out of everything. */
    void remove(Entries::iterator entry) {
        used_ -= entry->size;
        byKey_.erase(entry->key);
        entries_.erase(entry);
    }

    long long limit_;
    long long used_ = 0;
    long long now_ = 0;
    // Every entry is in all three.
    Entries entries_;  // the one unused for longest first
    std::unordered_map<int, Entries::iterator> byKey_;
    std::set<std::pair<long long, int>> byEnd_;  // (until, key)
};
