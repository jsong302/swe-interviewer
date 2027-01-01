#include "account.h"

void Account::trade(Contract& contract, long long lots, long long price) {
    Position& position = positions_[&contract.product];
    const long long before = contract.lotsOf(*this);
    need_ -= position.need(contract.product);
    position.change(before, before + lots);
    need_ += position.need(contract.product);
    contract.hold(*this, before + lots);
    lots_[&contract] = before + lots;
    if (before + lots == 0) {
        lots_.erase(&contract);
    }
    cash_ -= lots * price;
}

long long Account::worth() const {
    long long worth = cash_;
    for (const auto& [contract, held] : lots_) {
        worth += held * contract->price;
    }
    return worth;
}
