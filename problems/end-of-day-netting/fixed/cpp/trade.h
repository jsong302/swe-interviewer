#pragma once

#include <string>

enum class Status {
    counts,
    on_hold,    // may count again later
    cancelled,  // never counts again
};

/// One trade between two members, as of its latest version.
struct Trade {
    std::string id;
    std::string buyer;
    std::string seller;
    std::string symbol;
    long long qty;
    long long price;
    int version = 1;
    Status status = Status::counts;

    long long value() const { return qty * price; }

    Trade amended(int new_version, long long new_qty, long long new_price) const {
        return {id, buyer, seller, symbol, new_qty, new_price, new_version, status};
    }

    Trade now(Status new_status) const { return {id, buyer, seller, symbol, qty, price, version, new_status}; }
};
