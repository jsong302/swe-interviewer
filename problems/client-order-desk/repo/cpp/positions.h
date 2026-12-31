#pragma once

#include <string>
#include <unordered_map>

using SharesBySymbol = std::unordered_map<std::string, long long>;

/// Shares each client holds in each symbol. Below zero means sold short.
class Positions {
public:
    void add(const std::string& client, const std::string& symbol, long long shares) { held_[client][symbol] += shares; }

    /// Every symbol the client has traded today, with the shares held.
    SharesBySymbol of(const std::string& client) const {
        const auto found = held_.find(client);
        return found == held_.end() ? SharesBySymbol{} : found->second;
    }

    long long get(const std::string& client, const std::string& symbol) const {
        const SharesBySymbol held = of(client);
        const auto found = held.find(symbol);
        return found == held.end() ? 0 : found->second;
    }

private:
    std::unordered_map<std::string, SharesBySymbol> held_;
};
