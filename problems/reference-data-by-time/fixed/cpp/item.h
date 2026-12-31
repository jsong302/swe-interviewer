#pragma once

#include <map>
#include <string>
#include <utility>

#include "history.h"
#include "lifetime.h"

/// An instrument, or something that instruments share facts through.
class Item {
public:
    Item(std::string id, const Item* parent, int order, long long start, int version)
        : id(std::move(id)), parent(parent), order(order), lifetime(start, version) {}

    const std::string id;
    const Item* const parent;  // null at the top
    const int order;           // how many items were added before this one
    Lifetime lifetime;

    History& history(const std::string& field) { return histories_[field]; }

    /// The records of a field, or null if it never had any.
    const History* findHistory(const std::string& field) const {
        const auto found = histories_.find(field);
        return found == histories_.end() ? nullptr : &found->second;
    }

    const std::map<std::string, History>& histories() const { return histories_; }

private:
    std::map<std::string, History> histories_;
};
