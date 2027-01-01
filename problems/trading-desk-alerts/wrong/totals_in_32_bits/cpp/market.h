#pragma once

#include <map>
#include <optional>
#include <string>
#include <utility>
#include <vector>

#include "ladder.h"

/// The numbers that we follow for each symbol.
enum class What { Price, Position, Open };

/// Prices, and the position and the open shares of the desk.
class Market {
public:
    Ladder& ladder(What what, const std::string& symbol) {
        const auto start = what == What::Price ? std::nullopt : std::optional(0LL);
        return ladders_.try_emplace({what, symbol}, start).first->second;
    }

    /// Takes the new number, or nothing if it is not known. Returns the conditions with another value.
    std::vector<Condition*> set(What what, const std::string& symbol, std::optional<long long> number) {
        return ladder(what, symbol).moveTo(number);
    }

    std::vector<Condition*> add(What what, const std::string& symbol, long long shares) {
        Ladder& found = ladder(what, symbol);
        return found.moveTo(static_cast<int>(found.number().value_or(0) + shares));
    }

private:
    std::map<std::pair<What, std::string>, Ladder> ladders_;
};
