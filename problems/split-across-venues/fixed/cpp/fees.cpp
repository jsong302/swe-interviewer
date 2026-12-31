#include "fees.h"

#include <algorithm>
#include <iterator>

long long Fees::current() const {
    return std::prev(tiers_.upper_bound(filled_))->second;
}

long long Fees::charge(long long quantity) {
    long long total = 0;
    while (quantity > 0) {
        const auto next = tiers_.upper_bound(filled_);
        const long long part = next == tiers_.end() ? quantity : std::min(quantity, next->first - filled_);
        total += part * std::prev(next)->second;
        filled_ += part;
        quantity -= part;
    }
    return total;
}
