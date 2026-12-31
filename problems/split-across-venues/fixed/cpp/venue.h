#pragma once

#include <algorithm>
#include <map>
#include <string>
#include <utility>

#include "fees.h"
#include "side.h"

struct Quote {
    long long price;
    long long size;
};

/// A place to trade, its terms and what it shows at the moment.
class Venue {
public:
    Venue(std::string name, long long fee, long long lot) : name(std::move(name)), lot(lot), fees(fee) {}

    const std::string name;
    const long long lot;
    Fees fees;

    /// What the venue shows to our orders on a side, or null if it never sent a quote.
    const Quote* quote(Side side) const {
        const auto found = quotes_.find(side);
        return found == quotes_.end() ? nullptr : &found->second;
    }

    void show(Side side, const Quote& quote) { quotes_[side] = quote; }

    /// Lowers the shown size after a fill.
    void takeOff(Side side, long long price, long long quantity) {
        const auto found = quotes_.find(side);
        if (found != quotes_.end() && found->second.price == price) {
            found->second.size = std::max(0LL, found->second.size - quantity);
        }
    }

    /// The part of a quantity that can be sent here.
    long long wholeLots(long long quantity) const { return std::max(0LL, quantity) / lot * lot; }

private:
    std::map<Side, Quote> quotes_;
};
