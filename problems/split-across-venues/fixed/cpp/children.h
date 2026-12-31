#pragma once

#include <deque>
#include <map>
#include <tuple>
#include <unordered_map>

#include "child.h"

/// All children ever sent. Every change to a child's open shares goes through here, to keep the counts right.
class Children {
public:
    const Child& send(const Order& order, Venue& venue, long long quantity, long long price);
    void fill(Child& child, long long quantity);
    bool finish(Child& child, long long total);

    /// Null for an unknown number.
    Child* find(int number);

    long long openFor(const Order& order) const;

    /// Our open shares that count against what a venue shows.
    long long openAt(const Venue& venue, Side side, long long price) const;

private:
    using Level = std::tuple<const Venue*, Side, long long>;

    void count(const Child& child, long long change);

    std::deque<Child> all_;
    std::unordered_map<const Order*, long long> openFor_;
    std::map<Level, long long> openAt_;
};
