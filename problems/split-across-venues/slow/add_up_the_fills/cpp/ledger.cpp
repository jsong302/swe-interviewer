#include "ledger.h"

bool Ledger::record(const Child& child, const std::string& fillId, long long quantity) {
    if (!seen_.emplace(&child.venue, fillId).second) {
        return false;
    }
    const long long fee = child.venue.fees.charge(quantity);
    Totals& order = totals_[&child.order];
    fills_.push_back({&child.order, quantity});
    order.money += afterFee(child.order.side, quantity * child.price, fee);
    return true;
}

Ledger::Totals Ledger::totals(const Order& order) const {
    const auto found = totals_.find(&order);
    return found == totals_.end() ? Totals{} : found->second;
}
