#include "book.h"

#include <algorithm>

std::vector<Order*> Book::openOrders(Side side, const Bar& bar) const {
    std::vector<Order*> found;
    for (Order* order : orders_) {
        if (order->side == side && order->isOpen(bar)) {
            found.push_back(order);
        }
    }
    std::ranges::sort(found, TradesFirst{});
    return found;
}
