#pragma once

#include <map>
#include <optional>
#include <utility>
#include <vector>

#include "level_update.h"
#include "quote.h"

using PriceAndSize = std::pair<long long, long long>;

/// One side of an order book.
class Levels {
public:
    explicit Levels(Side side) : sizes_(BestFirst{side}) {}

    void set(long long price, long long size) {
        if (size == 0) {
            sizes_.erase(price);
        } else {
            sizes_[price] = size;
        }
    }

    void replace(const std::vector<PriceAndSize>& levels) {
        sizes_.clear();
        sizes_.insert(levels.begin(), levels.end());
    }

    void clear() { sizes_.clear(); }

    /// The best price and its size.
    std::optional<Level> best() const {
        if (sizes_.empty()) return std::nullopt;
        const auto& [price, size] = *sizes_.begin();
        return Level{price, size};
    }

private:
    struct BestFirst {
        Side side;
        bool operator()(long long a, long long b) const { return side == Side::bid ? a > b : a < b; }
    };

    std::map<long long, long long, BestFirst> sizes_;  // by price
};
