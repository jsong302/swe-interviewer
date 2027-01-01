#include "account.h"

void Account::trade(const Contract& contract, long long lots, long long price) {
    Position& position = positions_[&contract.product];
    position.trade(contract, lots, price);
    if (position.isEmpty()) {
        positions_.erase(&contract.product);
    }
}

long long Account::worth() const {
    long long worth = cash_;
    for (const auto& [product, position] : positions_) {
        worth += position.result();
    }
    return worth;
}

long long Account::need() const {
    long long need = 0;
    for (const auto& [product, position] : positions_) {
        need += position.need(*product);
    }
    return need;
}
