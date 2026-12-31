#pragma once

#include <string>

/// One trade between two members, as of its latest version.
struct Trade {
    std::string id;
    std::string buyer;
    std::string seller;
    std::string symbol;
    long long qty;
    long long price;
    int version = 1;

    long long value() const { return qty * price; }

    /// The trade that takes this one back.
    Trade opposite() const {
        Trade result = *this;
        result.qty = -qty;
        return result;
    }
};
