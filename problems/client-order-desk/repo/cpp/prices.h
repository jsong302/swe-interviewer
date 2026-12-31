#pragma once

#include <string>
#include <unordered_map>

/// The latest price of each symbol, in cents.
class Prices {
public:
    void update(const std::string& symbol, long long price) { latest_[symbol] = price; }
    bool known(const std::string& symbol) const { return latest_.contains(symbol); }
    long long latest(const std::string& symbol) const { return latest_.at(symbol); }

private:
    std::unordered_map<std::string, long long> latest_;
};
