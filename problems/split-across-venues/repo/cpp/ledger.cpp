#include "ledger.h"

#include <algorithm>

bool Ledger::record(const Child& child, const std::string& fillId, long long quantity) {
    std::vector<Fill>& known = fills_[&child.order];
    if (std::ranges::find(known, fillId, &Fill::id) != known.end()) {
        return false;
    }
    known.push_back({fillId, quantity, quantity * afterFee(child.order.side, child.price, child.venue.fee)});
    return true;
}

long long Ledger::filled(const Order& order) const {
    long long total = 0;
    for (const Fill& fill : fillsOf(order)) {
        total += fill.quantity;
    }
    return total;
}

long long Ledger::money(const Order& order) const {
    long long total = 0;
    for (const Fill& fill : fillsOf(order)) {
        total += fill.money;
    }
    return total;
}

const std::vector<Ledger::Fill>& Ledger::fillsOf(const Order& order) const {
    static const std::vector<Fill> none;
    const auto found = fills_.find(&order);
    return found == fills_.end() ? none : found->second;
}
