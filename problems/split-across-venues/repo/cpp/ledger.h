#pragma once

#include <string>
#include <unordered_map>
#include <vector>

#include "child.h"

/// The fills of each order.
class Ledger {
public:
    /// Returns false for a fill that is already here.
    bool record(const Child& child, const std::string& fillId, long long quantity);

    long long filled(const Order& order) const;
    long long money(const Order& order) const;

private:
    struct Fill {
        std::string id;
        long long quantity;
        long long money;
    };

    const std::vector<Fill>& fillsOf(const Order& order) const;

    std::unordered_map<const Order*, std::vector<Fill>> fills_;
};
