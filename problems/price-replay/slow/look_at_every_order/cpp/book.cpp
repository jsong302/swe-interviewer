#include "book.h"

#include <algorithm>

std::vector<Order*> Book::openOrders(Side side, const Bar& bar) {
    std::erase_if(orders_, [](const Order* order) { return order->left() == 0; });
    std::vector<Order*> found;
    for (Order* order : orders_) {
        if (order->side == side && order->isOpen(bar)) {
            found.push_back(order);
        }
    }
    std::ranges::sort(found, TradesFirst{});
    return found;
}

void Book::split(long long ratio) {
    for (Order* order : orders_) {
        order->split(ratio);
    }
}
