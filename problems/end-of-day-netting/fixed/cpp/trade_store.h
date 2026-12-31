#pragma once

#include <optional>
#include <string>
#include <unordered_map>

#include "trade.h"

/// All trades by id, also those that do not count at the moment.
class TradeStore {
public:
    std::optional<Trade> find(const std::string& id) const {
        const auto found = trades_.find(id);
        return found == trades_.end() ? std::nullopt : std::optional(found->second);
    }

    /// Adds a trade, or replaces an earlier version of it.
    void put(const Trade& trade) { trades_.insert_or_assign(trade.id, trade); }

private:
    std::unordered_map<std::string, Trade> trades_;
};
