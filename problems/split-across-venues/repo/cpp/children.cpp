#include "children.h"

const Child& Children::send(const Order& order, Venue& venue, long long quantity, long long price) {
    const int number = static_cast<int>(all_.size()) + 1;
    return all_.emplace_back(number, order, venue, quantity, price);
}

Child* Children::find(int number) {
    return number >= 1 && number <= static_cast<int>(all_.size()) ? &all_[number - 1] : nullptr;
}

long long Children::openFor(const Order& order) const {
    long long open = 0;
    for (const Child& child : all_) {
        if (&child.order == &order) {
            open += child.open();
        }
    }
    return open;
}

long long Children::openAt(const Venue& venue, Side side, long long price) const {
    long long open = 0;
    for (const Child& child : all_) {
        if (&child.venue == &venue && child.order.side == side && child.price == price) {
            open += child.open();
        }
    }
    return open;
}
