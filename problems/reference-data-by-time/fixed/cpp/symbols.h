#pragma once

#include <set>
#include <string>
#include <unordered_map>

#include "item.h"

/// Finds the item behind a symbol.
class Symbols {
public:
    /// Must be called when an item gets a record with this symbol.
    void note(const std::string& symbol, const Item& item) { everUsed_[symbol].insert(&item); }

    /// Null if no item uses the symbol at that time.
    const Item* find(const std::string& symbol, long long time) const;

private:
    // Every item that ever had the symbol. Which of them has it at a given time is up to their histories.
    std::unordered_map<std::string, std::set<const Item*>> everUsed_;
};
