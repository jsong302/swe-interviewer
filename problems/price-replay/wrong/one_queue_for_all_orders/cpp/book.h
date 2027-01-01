#pragma once

#include <map>
#include <set>

#include "order.h"

/// The orders of one symbol.
///
/// The order that trades first on each side is in front. Orders that are not open are dropped when they get there.
class Book {
public:
    void add(Order& order) { sides_[order.side].insert(&order); }

    /// The order on one side that trades next in this bar, if the price allows it. Null if there is none.
    Order* first(Side side, const Bar& bar);

    void split(long long ratio);

private:
    std::map<Side, std::set<Order*, TradesFirst>> sides_;
};
