#include "account.h"

void Account::trade(const std::string& symbol, Side side, long long quantity, long long price, long long fee) {
    shares_[symbol] += signOf(side) * quantity;
    cash_ -= signOf(side) * quantity * price + fee;
    costs_ += fee;
}

void Account::mark(const std::string& symbol, long long price) {
    long long& value = values_[symbol];
    value_ -= value;
    value = shares(symbol) * price;
    value_ += value;
}

long long Account::shares(const std::string& symbol) const {
    const auto found = shares_.find(symbol);
    return found == shares_.end() ? 0 : found->second;
}
