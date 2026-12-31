#include "order_store.h"

#include <utility>

void OrderStore::add(Order order) {
    Order& added = orders_.emplace_back(std::move(order));
    by_id_[added.id] = &added;
}

Order* OrderStore::find(const std::string& id) {
    const auto found = by_id_.find(id);
    return found == by_id_.end() ? nullptr : found->second;
}

std::vector<const Order*> OrderStore::working(const std::string& client) const {
    std::vector<const Order*> result;
    for (const Order& order : orders_) {
        if (order.client == client && order.state == State::working) result.push_back(&order);
    }
    return result;
}
