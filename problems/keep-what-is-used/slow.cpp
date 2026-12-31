// stage: 2
// Looks at every result for its end each time the clock moves.
#include <iterator>
#include <limits>
#include <list>
#include <unordered_map>

class ResultStore {
public:
    explicit ResultStore(long long limit) : limit_(limit) {}

    int get(int key) {
        const auto found = byKey_.find(key);
        if (found == byKey_.end()) return -1;
        entries_.splice(entries_.end(), entries_, found->second);
        return found->second->value;
    }

    void put(int key, int value) { putUntil(key, value, std::numeric_limits<long long>::max()); }

    void putUntil(int key, int value, long long until) {
        if (const auto old = byKey_.find(key); old != byKey_.end()) {
            entries_.erase(old->second);
            byKey_.erase(old);
        }
        if (until <= now_) return;
        if (used() == limit_) {
            byKey_.erase(entries_.front().key);
            entries_.pop_front();
        }
        entries_.push_back({key, value, until});
        byKey_[key] = std::prev(entries_.end());
    }

    void setTime(long long now) {
        now_ = now;
        for (auto e = entries_.begin(); e != entries_.end();) {
            if (e->until <= now) {
                byKey_.erase(e->key);
                e = entries_.erase(e);
            } else {
                ++e;
            }
        }
    }

    long long used() const { return static_cast<long long>(entries_.size()); }

private:
    struct Entry {
        int key, value;
        long long until;
    };
    long long limit_, now_ = 0;
    std::list<Entry> entries_;
    std::unordered_map<int, std::list<Entry>::iterator> byKey_;
};
