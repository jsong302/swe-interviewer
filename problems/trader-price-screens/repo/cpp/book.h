#pragma once

#include <string>
#include <utility>
#include <vector>

#include "level_update.h"
#include "levels.h"
#include "quote.h"

/// The order book of one symbol, and whether we can trust it.
class Book {
public:
    explicit Book(std::string symbol) : symbol_(std::move(symbol)) {}

    void on_update(const LevelUpdate& update);
    void on_gap() { sure_ = false; }
    bool on_snapshot(long long number, const std::vector<PriceAndSize>& bids, const std::vector<PriceAndSize>& asks);

    Quote quote() const;

private:
    void apply(const LevelUpdate& update);

    std::string symbol_;
    Levels bids_{Side::bid};
    Levels asks_{Side::ask};
    bool sure_ = true;
    long long snapshot_number_ = 0;
    std::vector<LevelUpdate> kept_;
};
