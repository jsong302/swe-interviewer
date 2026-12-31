#pragma once

#include <map>

/// What a venue charges for each share, which depends on how many we have filled there.
class Fees {
public:
    explicit Fees(long long base) : tiers_{{0, base}} {}

    /// Returns false if there is a tier for that volume already.
    bool addTier(long long volume, long long fee) { return tiers_.emplace(volume, fee).second; }

    /// The fee of the next share.
    long long current() const;

    /// Counts a fill and returns the fee for all of it.
    long long charge(long long quantity);

private:
    std::map<long long, long long> tiers_;  // shares filled before a fee applies, and that fee
    long long filled_ = 0;
};
