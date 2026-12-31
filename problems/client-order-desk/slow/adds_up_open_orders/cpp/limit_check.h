#pragma once

#include <string>
#include <unordered_map>

#include "exposure.h"

/// Decides whether a client may add shares to the market.
class LimitCheck {
public:
    explicit LimitCheck(const Exposure& exposure) : exposure_(exposure) {}

    void set(const std::string& client, long long limit) { limits_[client] = limit; }

    bool allows(const std::string& client, const std::string& symbol, Side side, long long shares) const {
        const auto found = limits_.find(client);
        const long long limit = found == limits_.end() ? 0 : found->second;
        const long long after = exposure_.with_more(client, symbol, side, shares);
        return after <= limit || after <= exposure_.of(client);
    }

private:
    const Exposure& exposure_;
    std::unordered_map<std::string, long long> limits_;
};
