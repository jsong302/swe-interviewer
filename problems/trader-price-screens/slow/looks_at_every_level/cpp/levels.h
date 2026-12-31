#pragma once

#include <algorithm>
#include <optional>
#include <unordered_map>
#include <utility>
#include <vector>

#include "level_update.h"
#include "quote.h"

using PriceAndSize = std::pair<long long, long long>;

/// One side of an order book.
class Levels {
public:
    explicit Levels(Side side) : side_(side) {}

    void set(long long price, long long size) {
        if (size == 0) {
            sizes_.erase(price);
        } else {
            sizes_[price] = size;
        }
    }

    void replace(const std::vector<PriceAndSize>& levels) {
        sizes_ = {levels.begin(), levels.end()};
    }

    void clear() { sizes_.clear(); }

    /// The best price and its size.
    std::optional<Level> best() const {
        const auto found = std::min_element(sizes_.begin(), sizes_.end(), [this](const auto& a, const auto& b) {
            return side_ == Side::bid ? a.first > b.first : a.first < b.first;
        });
        if (found == sizes_.end()) return std::nullopt;
        return Level{found->first, found->second};
    }

private:
    Side side_;
    std::unordered_map<long long, long long> sizes_;  // by price
};
