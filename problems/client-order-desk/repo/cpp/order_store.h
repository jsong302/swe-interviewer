#pragma once

#include <deque>
#include <string>
#include <unordered_map>
#include <vector>

#include "order.h"

/// All orders of the day, in the order the exchange holds them.
class OrderStore {
public:
    void add(Order order);

    /// Null if there is no such order. An order never moves in memory.
    Order* find(const std::string& id);

    /// The client's orders that are working at the exchange.
    std::vector<const Order*> working(const std::string& client) const;

private:
    std::deque<Order> orders_;
    std::unordered_map<std::string, Order*> by_id_;
};
