#pragma once

#include <deque>
#include <string>

#include "item.h"

/// Finds the item behind a symbol.
class Symbols {
public:
    /// The items must be in the order they were added, and must outlive this object.
    explicit Symbols(const std::deque<Item>& items) : items_(items) {}

    /// Null if no item uses the symbol at that time.
    const Item* find(const std::string& symbol, long long time) const;

private:
    const std::deque<Item>& items_;
};
