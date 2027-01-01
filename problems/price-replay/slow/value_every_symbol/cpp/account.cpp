#include "account.h"

void Account::trade(const std::string& symbol, Side side, long long quantity, long long price, long long fee) {
    shares_[symbol] += signOf(side) * quantity;
    cash_ -= signOf(side) * quantity * price + fee;
    costs_ += fee;
}

void Account::mark(const std::string& symbol, long long price) {
    values_[symbol] = shares(symbol) * price;
}

long long Account::value() const {
    long long sum = 0;
    for (const auto& [symbol, value] : values_) {
        sum += value;
    }
    return sum;
}

long long Account::shares(const std::string& symbol) const {
    const auto found = shares_.find(symbol);
    return found == shares_.end() ? 0 : found->second;
}
