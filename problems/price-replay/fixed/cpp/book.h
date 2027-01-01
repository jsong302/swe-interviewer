#pragma once

#include <deque>
#include <map>
#include <set>

#include "order.h"

/// The orders of one symbol.
///
/// Orders wait in `onTheWay_` until a bar starts after they arrive. Then they move to their side, where the one that
/// trades first is in front. Finished and cancelled orders are dropped when they get there.
class Book {
public:
    void add(Order& order) { onTheWay_.push_back(&order); }

    /// Lets in the orders that arrived before the bar.
    void start(const Bar& bar);

    /// The order on one side that trades next in this bar, if the price allows it. Null if there is none.
    Order* first(Side side, const Bar& bar);

    void split(long long ratio);

private:
    std::deque<Order*> onTheWay_;  // the delay is always the same, so the first one sent arrives first
    std::map<Side, std::set<Order*, TradesFirst>> sides_;
};
