#pragma once

#include <array>
#include <deque>
#include <string>
#include <unordered_map>
#include <vector>

#include "children.h"
#include "ledger.h"
#include "order.h"
#include "venue.h"

/// Splits orders across venues and tracks what became of them.
class Router {
public:
    Router() = default;
    Router(const Router&) = delete;  // children refer to its orders and venues
    Router& operator=(const Router&) = delete;

    bool addVenue(const std::string& name, long long fee, long long lot);
    bool addTier(const std::string& venue, long long volume, long long fee);
    void quote(const std::string& venue, const std::string& side, long long price, long long size);
    std::vector<std::string> submit(const std::string& order, const std::string& side, long long quantity,
                                    long long limit);
    std::vector<std::string> route(const std::string& order);
    bool fill(int child, const std::string& fillId, long long quantity);
    bool done(int child, long long total);

    /// Shares filled, shares open, shares not sent, and money.
    std::array<long long, 4> status(const std::string& order) const;

private:
    Venue* findVenue(const std::string& name);
    long long notSent(const Order& order) const;

    std::deque<Venue> venues_;                       // in the order added; a deque never moves them
    std::unordered_map<std::string, Order> orders_;  // nor does this map move its orders
    Children children_;
    Ledger ledger_;
};
