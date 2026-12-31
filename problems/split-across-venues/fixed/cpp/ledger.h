#pragma once

#include <set>
#include <string>
#include <unordered_map>
#include <utility>

#include "child.h"

/// The fills of each order.
class Ledger {
public:
    /// Returns false for a fill that is already here. Fees are charged once, when a fill is first seen.
    bool record(const Child& child, const std::string& fillId, long long quantity);

    long long filled(const Order& order) const { return totals(order).filled; }
    long long money(const Order& order) const { return totals(order).money; }

private:
    struct Totals {
        long long filled = 0;
        long long money = 0;
    };

    Totals totals(const Order& order) const;

    std::set<std::pair<const Venue*, std::string>> seen_;  // a fill id means nothing without its venue
    std::unordered_map<const Order*, Totals> totals_;
};
