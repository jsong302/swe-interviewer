#pragma once

#include <algorithm>
#include <optional>
#include <tuple>

#include "bar.h"
#include "side.h"

/// One order of the strategy and what has become of it.
struct Order {
    int number;
    Side side;
    long long quantity;
    std::optional<long long> limit;  // none for a market order
    long long arrives;
    std::optional<long long> cancelled = std::nullopt;  // when the cancel arrives
    long long traded = 0;
    long long fee = 0;

    long long left() const { return quantity - traded; }

    /// Whether it can trade in this bar, if the price allows it.
    bool isOpen(const Bar& bar) const {
        return left() > 0 && arrives <= bar.start && (!cancelled || bar.start < *cancelled);
    }

    /// The price it trades at in this bar, or none if the prices do not reach its limit.
    std::optional<long long> priceIn(const Bar& bar) const {
        if (!limit) {
            return bar.first;
        }
        if (side == Side::Buy) {
            return bar.low < *limit ? std::optional(std::min(bar.first, *limit)) : std::nullopt;
        }
        return bar.high > *limit ? std::optional(std::max(bar.first, *limit)) : std::nullopt;
    }

    /// Changes what is still to trade into new shares. What has traded stays as it was.
    void split(long long ratio) {
        quantity = traded + left() * ratio;
        if (limit) {
            // Down for a buyer and up for a seller, so that the limit never gets worse.
            limit = side == Side::Buy ? *limit / ratio : (*limit + ratio - 1) / ratio;
        }
    }
};

/// Of two orders on the same side, whether the first one trades first.
struct TradesFirst {
    bool operator()(const Order* a, const Order* b) const { return rank(*a) < rank(*b); }

private:
    static std::tuple<bool, long long, int> rank(const Order& order) {
        return {order.limit.has_value(), -signOf(order.side) * order.limit.value_or(0), order.number};
    }
};
