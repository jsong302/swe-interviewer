#pragma once

#include <algorithm>
#include <cstdlib>
#include <string>
#include <unordered_map>

#include "order.h"

/// One client in one symbol.
struct Line {
    long long held = 0;  // below zero means sold short
    long long buying = 0;
    long long selling = 0;

    /// More shares can be filled, or fewer when `shares` is below zero.
    void open(Side side, long long shares) { (side == Side::buy ? buying : selling) += shares; }

    void fill(Side side, long long shares) {
        open(side, -shares);
        held += side == Side::buy ? shares : -shares;
    }

    /// The largest position, long or short, that the open shares could lead to.
    long long worst() const { return std::max(std::llabs(held + buying), std::llabs(held - selling)); }
};

/// Shares each client holds in each symbol, and shares that could still be filled.
class Positions {
public:
    using LineBySymbol = std::unordered_map<std::string, Line>;

    Line& line(const std::string& client, const std::string& symbol) { return lines_[client][symbol]; }

    /// A line without shares if the client has not traded this symbol.
    Line get(const std::string& client, const std::string& symbol) const {
        const LineBySymbol& lines = of(client);
        const auto found = lines.find(symbol);
        return found == lines.end() ? Line{} : found->second;
    }

    const LineBySymbol& of(const std::string& client) const {
        static const LineBySymbol none;
        const auto found = lines_.find(client);
        return found == lines_.end() ? none : found->second;
    }

private:
    std::unordered_map<std::string, LineBySymbol> lines_;
};
