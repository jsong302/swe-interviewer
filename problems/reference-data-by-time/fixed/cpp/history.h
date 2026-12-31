#pragma once

#include <functional>
#include <map>
#include <vector>

#include "fact.h"

/// The records of one field of one item. Nothing accepted is ever thrown away.
class History {
public:
    /// Takes a load or a withdrawal, unless one with the same or a higher revision came before.
    bool accept(const Fact& fact);

    /// The record in force at a time, or null.
    const Fact* at(long long time) const;

    /// The record that was in force at a time, going by what had arrived at that version, or null.
    const Fact* atVersion(long long time, int version) const;

private:
    // Both have the latest time first, so lower_bound finds the last time that is not after the one asked for.
    std::map<long long, std::vector<Fact>, std::greater<>> accepted_;  // oldest message first
    std::map<long long, Fact, std::greater<>> current_;                // latest message, unless withdrawn
};
