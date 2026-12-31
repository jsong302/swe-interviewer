#pragma once

#include <deque>

#include "child.h"

/// All children ever sent.
class Children {
public:
    const Child& send(const Order& order, Venue& venue, long long quantity, long long price);

    /// Null for an unknown number.
    Child* find(int number);

    long long openFor(const Order& order) const;

    /// Our open shares that count against what a venue shows.
    long long openAt(const Venue& venue, Side side, long long price) const;

private:
    std::deque<Child> all_;
};
