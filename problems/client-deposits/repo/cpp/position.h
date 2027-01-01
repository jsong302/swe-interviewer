#pragma once

#include <unordered_map>

#include "contract.h"

/// What one client holds in the contracts of one product.
class Position {
public:
    void trade(const Contract& contract, long long lots, long long price);

    bool isEmpty() const { return lots_.empty(); }

    /// What the client has gained, or lost if it is below zero, at the latest prices.
    long long result() const;

    long long need(const Product& product) const;

private:
    std::unordered_map<const Contract*, long long> lots_;
    long long paid_ = 0;  // for everything bought, less what was received for everything sold
};
