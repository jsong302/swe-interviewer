#pragma once

#include "product.h"

/// How many lots one client has bought and sold in one product.
class Position {
public:
    /// The lots in one of the contracts have changed.
    void change(long long before, long long after);

    long long need(const Product& product) const { return product.need(bought_, sold_); }

private:
    long long bought_ = 0;
    long long sold_ = 0;
};
