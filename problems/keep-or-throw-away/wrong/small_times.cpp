// stage: 3
#include <cstddef>
#include <functional>
#include <limits>
#include <optional>
#include <queue>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

class KeyStore {
public:
    void set(const std::string& key, const std::string& value) { change(key, Entry{value, kForever}); }

    std::optional<std::string> get(const std::string& key) const {
        const auto found = entries_.find(key);
        if (found == entries_.end()) return std::nullopt;
        return found->second.value;
    }

    bool remove(const std::string& key) {
        if (!entries_.contains(key)) return false;
        change(key, std::nullopt);
        return true;
    }

    void begin() { marks_.push_back(log_.size()); }

    bool commit() {
        if (marks_.empty()) return false;
        marks_.pop_back();
        if (marks_.empty()) log_.clear();
        return true;
    }

    bool rollback() {
        if (marks_.empty()) return false;
        const std::size_t mark = marks_.back();
        marks_.pop_back();
        while (log_.size() > mark) {
            auto [key, before] = std::move(log_.back());
            log_.pop_back();
            put(key, std::move(before));
        }
        return true;
    }

    int count(const std::string& value) const {
        const auto found = holders_.find(value);
        return found == holders_.end() ? 0 : found->second;
    }

    void setUntil(const std::string& key, const std::string& value, long long until) {
        change(key, Entry{value, until});
        if (until > now_) ends_.emplace(until, key);
    }

    void advance(long long now) {
        now_ = static_cast<int>(now);
        while (!ends_.empty() && ends_.top().first <= now_) {
            const std::string key = ends_.top().second;
            ends_.pop();
            const auto found = entries_.find(key);
            if (found != entries_.end() && found->second.until <= now_) put(key, std::nullopt);
        }
    }

private:
    static constexpr long long kForever = std::numeric_limits<long long>::max();

    struct Entry {
        std::string value;
        long long until;
    };

    struct Change {
        std::string key;
        std::optional<Entry> before;
    };

    using End = std::pair<long long, std::string>;  // until, key

    void change(const std::string& key, std::optional<Entry> entry) {
        if (!marks_.empty()) {
            const auto found = entries_.find(key);
            log_.push_back({key, found == entries_.end() ? std::nullopt : std::optional<Entry>(found->second)});
        }
        put(key, std::move(entry));
    }

    /** The only place that writes an entry. Nothing, or an entry whose time is over, leaves no key. */
    void put(const std::string& key, std::optional<Entry> entry) {
        const auto old = entries_.find(key);
        if (old != entries_.end()) {
            const auto holder = holders_.find(old->second.value);
            if (--holder->second == 0) holders_.erase(holder);
            entries_.erase(old);
        }
        if (entry && entry->until > now_) {
            ++holders_[entry->value];
            entries_.emplace(key, *std::move(entry));
        }
    }

    int now_ = 0;
    std::unordered_map<std::string, Entry> entries_;  // every key that exists
    std::unordered_map<std::string, int> holders_;    // value -> how many keys hold it
    std::priority_queue<End, std::vector<End>, std::greater<>> ends_;  // some of these entries have been replaced since
    std::vector<Change> log_;                         // every change inside a transaction, the latest last
    std::vector<std::size_t> marks_;                  // size of the log at the start of each open transaction
};
