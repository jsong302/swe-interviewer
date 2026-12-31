#pragma once

#include <string>

#include "order.h"
#include "order_store.h"
#include "positions.h"
#include "prices.h"

/// Works out how much a client could have at risk, in cents.
class Exposure {
public:
    Exposure(const OrderStore& orders, const Positions& positions, const Prices& prices)
        : orders_(orders), positions_(positions), prices_(prices) {}

    long long of(const std::string& client) const { return total(client, {}, {}); }

    /// The exposure if the client had this many more shares open.
    long long with_more(const std::string& client, const std::string& symbol, Side side, long long shares) const;

private:
    long long total(const std::string& client, SharesBySymbol buying, SharesBySymbol selling) const;

    const OrderStore& orders_;
    const Positions& positions_;
    const Prices& prices_;
};
