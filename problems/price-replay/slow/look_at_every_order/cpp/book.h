#pragma once

#include <vector>

#include "order.h"

/// The orders of one symbol.
class Book {
public:
    void add(Order& order) { orders_.push_back(&order); }

    void split(long long ratio);

    /// The orders on one side that are open in this bar, in the order in which they trade.
    std::vector<Order*> openOrders(Side side, const Bar& bar);

private:
    std::vector<Order*> orders_;
};
