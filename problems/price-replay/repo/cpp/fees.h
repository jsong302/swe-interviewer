#pragma once

#include <algorithm>

#include "order.h"

/// What the broker charges.
class Fees {
public:
    Fees(long long rate, long long minimum) : rate_(rate), minimum_(minimum) {}

    /// Adds the fee for shares that an order has just traded, and returns it.
    long long charge(Order& order, long long quantity) const {
        const long long fee = std::max(minimum_, rate_ * quantity);
        order.fee += fee;
        return fee;
    }

private:
    long long rate_;
    long long minimum_;
};
