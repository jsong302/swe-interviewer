#include "account.h"

void Account::trade(Contract& contract, long long lots, long long price) {
    Position& position = positions_[&contract.product];
    const long long before = contract.lotsOf(*this);
    need_ -= position.need(contract.product);
    position.change(before, before + lots);
    need_ += position.need(contract.product);
    contract.hold(*this, before + lots);
    worth_ += lots * (contract.price - price);
}
