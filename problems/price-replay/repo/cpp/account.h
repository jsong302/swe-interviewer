#pragma once

#include <string>
#include <unordered_map>

#include "side.h"

/// The cash, the shares and the costs of the strategy.
class Account {
public:
    explicit Account(long long cash) : cash_(cash) {}

    void trade(const std::string& symbol, Side side, long long quantity, long long price, long long fee);

    /// Sets the price at which the shares of a symbol are valued.
    void mark(const std::string& symbol, long long price) { prices_[symbol] = price; }

    long long shares(const std::string& symbol) const;
    long long cash() const { return cash_; }
    long long costs() const { return costs_; }

    /// What all shares are worth.
    long long value() const;

private:
    std::unordered_map<std::string, long long> shares_;
    std::unordered_map<std::string, long long> prices_;
    long long cash_;
    long long costs_ = 0;
};
