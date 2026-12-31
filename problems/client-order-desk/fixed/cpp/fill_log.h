#pragma once

#include <string>
#include <unordered_map>
#include <unordered_set>

/// Recognises fills that the exchange sends again.
class FillLog {
public:
    /// Whether this fill has not been seen before. Remembers it.
    bool is_new(const std::string& order_id, int number) { return seen_[order_id].insert(number).second; }

private:
    std::unordered_map<std::string, std::unordered_set<int>> seen_;
};
