#pragma once

#include <set>
#include <string>

#include "item.h"

/// Finds the item behind a symbol.
class Symbols {
public:
    /// Must be called when an item gets a record with this symbol.
    void note(const std::string&, const Item& item) { items_.insert(&item); }

    /// Null if no item uses the symbol at that time.
    const Item* find(const std::string& symbol, long long time) const;

private:
    std::set<const Item*> items_;
};
