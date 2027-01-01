#include "book.h"

#include <vector>

Order* Book::first(Side side, const Bar& bar) {
    auto& waiting = sides_[side];
    while (!waiting.empty() && !(*waiting.begin())->isOpen(bar)) {
        waiting.erase(waiting.begin());
    }
    return waiting.empty() ? nullptr : *waiting.begin();
}

void Book::split(long long ratio) {
    for (auto& [side, waiting] : sides_) {
        // Rounding can make two limits equal, and then the older order goes first. So the set is filled again.
        const std::vector<Order*> orders(waiting.begin(), waiting.end());
        waiting.clear();
        for (Order* order : orders) {
            order->split(ratio);
        }
        waiting.insert(orders.begin(), orders.end());
    }
}
