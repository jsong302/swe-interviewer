#include "children.h"

const Child& Children::send(const Order& order, Venue& venue, long long quantity, long long price) {
    const int number = static_cast<int>(all_.size()) + 1;
    const Child& child = all_.emplace_back(number, order, venue, quantity, price);
    count(child, child.open());
    return child;
}

void Children::fill(Child& child, long long quantity) {
    child.fill(quantity);
    count(child, -quantity);
}

bool Children::finish(Child& child, long long total) {
    const long long before = child.open();
    if (!child.finish(total)) {
        return false;
    }
    count(child, child.open() - before);
    return true;
}

Child* Children::find(int number) {
    return number >= 1 && number <= static_cast<int>(all_.size()) ? &all_[number - 1] : nullptr;
}

long long Children::openFor(const Order& order) const {
    const auto found = openFor_.find(&order);
    return found == openFor_.end() ? 0 : found->second;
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

void Children::count(const Child& child, long long change) {
    openFor_[&child.order] += change;
    openAt_[{&child.venue, child.order.side, child.price}] += change;
}
