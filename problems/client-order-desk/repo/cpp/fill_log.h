#pragma once

#include <string>
#include <unordered_map>

/// Recognises fills that the exchange sends again.
class FillLog {
public:
    /// Whether this fill has not been seen before. Remembers it.
    bool is_new(const std::string& order_id, int number) {
        int& last = last_[order_id];
        if (number <= last) return false;
        last = number;
        return true;
    }

private:
    std::unordered_map<std::string, int> last_;
};
