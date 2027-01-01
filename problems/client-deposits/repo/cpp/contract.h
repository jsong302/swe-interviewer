#pragma once

#include "product.h"

/// One contract and its latest price.
struct Contract {
    const Product& product;
    long long price;
};
