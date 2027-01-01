#pragma once

#include <unordered_map>

#include "product.h"

class Account;

/// One contract, its latest price and who holds it.
struct Contract {
    const Product& product;
    long long price;
    bool expired = false;
    std::unordered_map<Account*, long long> holders = {};  // the lots of each client who has any

    long long lotsOf(Account& account) const;
    void hold(Account& account, long long lots);

    void moveTo(long long newPrice) { price = newPrice; }
};
