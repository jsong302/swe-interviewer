#include "fees.h"

#include <algorithm>
#include <iterator>

long long Fees::current() const {
    return std::prev(tiers_.upper_bound(filled_))->second;
}

long long Fees::charge(long long quantity) {
    const long long total = quantity * current();
    filled_ += quantity;
    return total;
}
