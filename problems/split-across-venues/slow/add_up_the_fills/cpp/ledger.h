#pragma once

#include <numeric>
#include <set>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

#include "child.h"

/// The fills of each order.
class Ledger {
public:
    /// Returns false for a fill that is already here. Fees are charged once, when a fill is first seen.
    bool record(const Child& child, const std::string& fillId, long long quantity);

    long long filled(const Order& order) const { return std::accumulate(fills_.begin(), fills_.end(), 0LL, [&order](long long sum, const Fill& fill) {
        return fill.order == &order ? sum + fill.quantity : sum;
    }); }
    long long money(const Order& order) const { return totals(order).money; }

private:
    struct Totals {
        long long money = 0;
    };

    struct Fill {
        const Order* order;
        long long quantity;
    };

    Totals totals(const Order& order) const;

    std::set<std::pair<const Venue*, std::string>> seen_;  // a fill id means nothing without its venue
    std::unordered_map<const Order*, Totals> totals_;
    std::vector<Fill> fills_;
};
