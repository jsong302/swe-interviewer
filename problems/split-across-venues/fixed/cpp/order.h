#pragma once

#include "side.h"

/// An order as the trader gave it.
struct Order {
    Side side;
    long long quantity;
    long long limit;
};
