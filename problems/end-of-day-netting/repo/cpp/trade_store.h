#pragma once

#include <optional>
#include <string>
#include <unordered_map>

#include "trade.h"

/// The trades that count, by id.
class TradeStore {
public:
    std::optional<Trade> find(const std::string& id) const {
        const auto found = trades_.find(id);
        return found == trades_.end() ? std::nullopt : std::optional(found->second);
    }

    /// Adds a trade, or replaces an earlier version of it.
    void put(const Trade& trade) { trades_.insert_or_assign(trade.id, trade); }

    void remove(const std::string& id) { trades_.erase(id); }

private:
    std::unordered_map<std::string, Trade> trades_;
};
