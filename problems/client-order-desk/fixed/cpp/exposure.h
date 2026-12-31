#pragma once

#include <string>

#include "order.h"
#include "positions.h"
#include "prices.h"

/// Works out how much a client could have at risk, in cents.
class Exposure {
public:
    Exposure(const Positions& positions, const Prices& prices) : positions_(positions), prices_(prices) {}

    long long of(const std::string& client) const;

    /// How much the exposure would grow if the client had this many more shares open.
    long long increase(const std::string& client, const std::string& symbol, Side side, long long shares) const;

private:
    const Positions& positions_;
    const Prices& prices_;
};
