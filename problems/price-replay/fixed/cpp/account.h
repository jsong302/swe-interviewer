#pragma once

#include <string>
#include <unordered_map>

#include "side.h"

/// The cash, the shares and the costs of the strategy.
class Account {
public:
    explicit Account(long long cash) : cash_(cash) {}

    void trade(const std::string& symbol, Side side, long long quantity, long long price, long long fee);

    /// Values the shares of a symbol at a new price.
    void mark(const std::string& symbol, long long price);

    /// More shares, worth the same together until the next price.
    void split(const std::string& symbol, long long ratio) { shares_[symbol] *= ratio; }

    long long shares(const std::string& symbol) const;
    long long cash() const { return cash_; }
    long long costs() const { return costs_; }

    /// What all shares are worth.
    long long value() const { return value_; }

private:
    std::unordered_map<std::string, long long> shares_;
    std::unordered_map<std::string, long long> values_;
    long long cash_;
    long long costs_ = 0;
    long long value_ = 0;  // the sum of `values_`
};
