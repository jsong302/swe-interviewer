#pragma once

#include <optional>
#include <string>

#include "order.h"
#include "venue.h"

/// The part of an order that went to one venue.
class Child {
public:
    Child(int number, const Order& order, Venue& venue, long long quantity, long long price)
        : number(number), order(order), venue(venue), quantity(quantity), price(price) {}

    const int number;
    const Order& order;
    Venue& venue;
    const long long quantity;
    const long long price;

    bool isDone() const { return total_.has_value(); }

    /// Shares that may still be reported as filled.
    long long open() const { return total_.value_or(quantity) - filled_; }

    void fill(long long shares) { filled_ += shares; }

    /// Returns false, and changes nothing, if the total makes no sense or the child is done already.
    bool finish(long long total) {
        if (isDone() || total < filled_ || total > quantity) {
            return false;
        }
        total_ = total;
        return true;
    }

    std::string text() const {
        return std::to_string(number) + " " + venue.name + " " + std::to_string(quantity) + " " + std::to_string(price);
    }

private:
    long long filled_ = 0;
    std::optional<long long> total_;  // what the venue filled altogether, known once it is done
};
