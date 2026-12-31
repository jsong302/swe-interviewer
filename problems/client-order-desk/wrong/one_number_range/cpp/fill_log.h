#pragma once

#include <string>
#include <unordered_set>

/// Recognises fills that the exchange sends again.
class FillLog {
public:
    /// Whether this fill has not been seen before. Remembers it.
    bool is_new(const std::string&, int number) { return seen_.insert(number).second; }

private:
    std::unordered_set<int> seen_;
};
