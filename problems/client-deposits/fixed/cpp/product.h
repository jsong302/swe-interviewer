#pragma once

#include <algorithm>

/// What contracts on the same goods have in common.
struct Product {
    long long rate;    // for a lot on its own
    long long spread;  // for a bought and a sold lot together

    long long need(long long bought, long long sold) const {
        const long long pairs = std::min(bought, sold);
        return pairs * spread + (std::max(bought, sold) - pairs) * rate;
    }
};
