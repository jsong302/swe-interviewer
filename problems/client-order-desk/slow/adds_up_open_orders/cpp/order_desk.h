#pragma once

#include <string>
#include <vector>

#include "exposure.h"
#include "fill_log.h"
#include "journal.h"
#include "limit_check.h"
#include "order_store.h"
#include "positions.h"
#include "prices.h"

/// The desk: takes requests from clients and messages from the exchange.
class OrderDesk {
public:
    OrderDesk() = default;
    OrderDesk(const OrderDesk&) = delete;  // its parts refer to each other
    OrderDesk& operator=(const OrderDesk&) = delete;

    // Settings and market data
    void setLimit(const std::string& client, long long limit);
    void price(const std::string& symbol, long long price);

    // Requests from clients
    std::string submit(const std::string& id, const std::string& client, const std::string& symbol,
                       const std::string& side, long long qty);
    std::string replace(const std::string& id, long long newQty);
    bool cancel(const std::string& id);
    std::vector<std::string> cancelAll(const std::string& client);

    // Messages from the exchange
    bool filled(const std::string& id, int number, long long qty);
    bool cancelled(const std::string& id);

    // Questions
    std::vector<std::string> working(const std::string& client) const;
    long long position(const std::string& client, const std::string& symbol) const;
    long long exposure(const std::string& client) const;
    std::vector<std::string> journal(const std::string& client, int count) const;

private:
    OrderStore orders_;
    Positions positions_;
    Prices prices_;
    Exposure exposure_{orders_, positions_, prices_};
    LimitCheck limits_{exposure_};
    FillLog fills_;
    Journal journal_;
};
