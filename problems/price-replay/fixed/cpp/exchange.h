#pragma once

#include <vector>

#include "bar.h"
#include "book.h"
#include "order.h"

struct Trade {
    Order* order;
    long long quantity;
    long long price;
};

/// Works out what the orders of one symbol trade in a bar.
class Exchange {
public:
    explicit Exchange(int share) : share_(share) {}

    std::vector<Trade> match(Book& book, const Bar& bar) const;

private:
    int share_;
};
