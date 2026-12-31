#include "order_store.h"

#include <utility>

void OrderStore::add(Order order) {
    Order& added = orders_.emplace_back(std::move(order));
    by_id_[added.id] = &added;
    added.place = next_place_++;
    queues_[added.client][added.place] = &added;
}

Order* OrderStore::find(const std::string& id) {
    const auto found = by_id_.find(id);
    return found == by_id_.end() ? nullptr : found->second;
}

void OrderStore::move_to_back(Order& order) {
    Queue& queue = queues_[order.client];
    queue.erase(order.place);
    order.place = next_place_++;
    queue[order.place] = &order;
}

std::vector<const Order*> OrderStore::working(const std::string& client) const {
    std::vector<const Order*> result = live(client);
    std::erase_if(result, [](const Order* order) { return order->state != State::working; });
    return result;
}

std::vector<const Order*> OrderStore::live(const std::string& client) const {
    std::vector<const Order*> result;
    if (const auto found = queues_.find(client); found != queues_.end()) {
        for (const auto& [place, order] : found->second) result.push_back(order);
    }
    return result;
}
