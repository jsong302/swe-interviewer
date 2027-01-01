#pragma once

#include <algorithm>

#include "order.h"

/// What the broker charges.
class Fees {
public:
    Fees(long long rate, long long minimum) : rate_(rate), minimum_(minimum) {}

    /// Brings the fee of an order up to date after a trade, and returns what was added.
    long long charge(Order& order) const {
        const long long added = std::max(minimum_, rate_ * order.traded) - order.fee;
        order.fee += added;
        return added;
    }

private:
    long long rate_;
    long long minimum_;
};
