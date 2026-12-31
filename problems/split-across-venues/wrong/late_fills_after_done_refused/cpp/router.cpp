#include "router.h"

#include <algorithm>

#include "ranking.h"

bool Router::addVenue(const std::string& name, long long fee, long long lot) {
    if (findVenue(name) != nullptr) {
        return false;
    }
    venues_.emplace_back(name, fee, lot);
    return true;
}

bool Router::addTier(const std::string& venue, long long volume, long long fee) {
    Venue* found = findVenue(venue);
    return found != nullptr && found->fees.addTier(volume, fee);
}

void Router::quote(const std::string& venue, const std::string& side, long long price, long long size) {
    if (Venue* found = findVenue(venue)) {
        found->show(sideOf(side), {price, size});
    }
}

std::vector<std::string> Router::submit(const std::string& order, const std::string& side, long long quantity,
                                        long long limit) {
    const bool isNew = orders_.try_emplace(order, Order{sideOf(side), quantity, limit}).second;
    return isNew ? route(order) : std::vector<std::string>{};
}

std::vector<std::string> Router::route(const std::string& order) {
    const auto found = orders_.find(order);
    if (found == orders_.end()) {
        return {};
    }
    const Order& wanted = found->second;
    std::vector<std::string> sent;
    for (Venue* venue : bestFirst(wanted, venues_)) {
        const Quote& quote = *venue->quote(wanted.side);
        const long long available = quote.size - children_.openAt(*venue, wanted.side, quote.price);
        const long long quantity = venue->wholeLots(std::min(notSent(wanted), available));
        if (quantity > 0) {
            sent.push_back(children_.send(wanted, *venue, quantity, quote.price).text());
        }
    }
    return sent;
}

bool Router::fill(int child, const std::string& fillId, long long quantity) {
    Child* found = children_.find(child);
    if (found == nullptr || found->isDone() || quantity > found->open() || !ledger_.record(*found, fillId, quantity)) {
        return false;
    }
    children_.fill(*found, quantity);
    found->venue.takeOff(found->order.side, found->price, quantity);
    return true;
}

bool Router::done(int child, long long total) {
    Child* found = children_.find(child);
    return found != nullptr && children_.finish(*found, total);
}

std::array<long long, 4> Router::status(const std::string& order) const {
    const auto found = orders_.find(order);
    if (found == orders_.end()) {
        return {};
    }
    const Order& known = found->second;
    return {ledger_.filled(known), children_.openFor(known), notSent(known), ledger_.money(known)};
}

Venue* Router::findVenue(const std::string& name) {
    const auto found = std::ranges::find(venues_, name, &Venue::name);
    return found == venues_.end() ? nullptr : &*found;
}

long long Router::notSent(const Order& order) const {
    return order.quantity - ledger_.filled(order) - children_.openFor(order);
}
