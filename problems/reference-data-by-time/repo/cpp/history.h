#pragma once

#include <unordered_map>

#include "fact.h"

/// The records of one field of one item.
class History {
public:
    bool load(const Fact& fact);
    bool withdraw(long long time, int revision);

    /// The record in force at a time, or null.
    const Fact* at(long long time) const;

private:
    bool isNewer(long long time, int revision) const;

    std::unordered_map<long long, Fact> facts_;
};
