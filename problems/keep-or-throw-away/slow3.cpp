// stage: 2
#include <optional>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

/** Remembers the old values of each transaction in a map of its own, and joins two maps at every inner commit. */
class KeyStore {
public:
    void set(const std::string& key, const std::string& value) { change(key, value); }

    std::optional<std::string> get(const std::string& key) const {
        const auto found = values_.find(key);
        return found == values_.end() ? std::nullopt : std::optional<std::string>(found->second);
    }

    bool remove(const std::string& key) {
        if (!values_.contains(key)) return false;
        change(key, std::nullopt);
        return true;
    }

    void begin() { before_.emplace_back(); }

    bool commit() {
        if (before_.empty()) return false;
        const auto inner = std::move(before_.back());
        before_.pop_back();
        if (!before_.empty())
            for (const auto& [key, value] : inner) before_.back().try_emplace(key, value);
        return true;
    }

    bool rollback() {
        if (before_.empty()) return false;
        const auto inner = std::move(before_.back());
        before_.pop_back();
        for (const auto& [key, value] : inner) put(key, value);
        return true;
    }

    int count(const std::string& value) const {
        const auto found = holders_.find(value);
        return found == holders_.end() ? 0 : found->second;
    }

private:
    using Value = std::optional<std::string>;

    void change(const std::string& key, const Value& value) {
        if (!before_.empty()) before_.back().try_emplace(key, get(key));
        put(key, value);
    }

    void put(const std::string& key, const Value& value) {
        if (const auto old = values_.find(key); old != values_.end()) {
            --holders_[old->second];
            values_.erase(old);
        }
        if (!value) return;
        values_[key] = *value;
        ++holders_[*value];
    }

    std::unordered_map<std::string, std::string> values_;
    std::unordered_map<std::string, int> holders_;
    std::vector<std::unordered_map<std::string, Value>> before_;
};
