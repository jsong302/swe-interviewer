#pragma once

#include <deque>
#include <map>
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

    /// Call this when nothing more can happen to an order. It can still be found by id.
    void finished(const Order& order) { queues_[order.client].erase(order.place); }

    void move_to_back(Order& order);

    /// The client's orders that may still be filled.
    std::vector<const Order*> live(const std::string& client) const;

    /// The client's orders that are working at the exchange.
    std::vector<const Order*> working(const std::string& client) const;

private:
    using Queue = std::map<long long, const Order*>;  // by place

    std::deque<Order> orders_;
    std::unordered_map<std::string, Order*> by_id_;
    std::unordered_map<std::string, Queue> queues_;  // orders that may still be filled, by client
    long long next_place_ = 0;
};
