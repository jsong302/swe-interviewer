#pragma once

#include <optional>
#include <string>
#include <unordered_map>

struct Change {
    int version;
    bool is_cancel;
    long long qty = 0;
    long long price = 0;
};

/// Changes that arrived before the trade they belong to.
class EarlyChanges {
public:
    void keep(const std::string& trade_id, const Change& change) {
        const auto [kept, added] = latest_.try_emplace(trade_id, change);
        if (!added && change.version > kept->second.version) kept->second = change;
    }

    /// The latest change for this trade, if there is one. It is not kept any longer.
    std::optional<Change> take(const std::string& trade_id) {
        const auto node = latest_.extract(trade_id);
        return node ? std::optional(node.mapped()) : std::nullopt;
    }

private:
    std::unordered_map<std::string, Change> latest_;
};
