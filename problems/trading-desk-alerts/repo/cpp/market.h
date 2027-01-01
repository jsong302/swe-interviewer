#pragma once

#include <map>
#include <optional>
#include <string>
#include <utility>

/// The numbers that we follow for each symbol.
enum class What { Price, Position, Open };

/// Prices, and the position and the open shares of the desk.
class Market {
public:
    /// Empty for a price that we do not know.
    std::optional<long long> number(What what, const std::string& symbol) const {
        const auto found = numbers_.find({what, symbol});
        if (found != numbers_.end()) {
            return found->second;
        }
        return what == What::Price ? std::nullopt : std::optional(0LL);
    }

    void set(What what, const std::string& symbol, long long number) { numbers_[{what, symbol}] = number; }

    void forget(What what, const std::string& symbol) { numbers_.erase({what, symbol}); }

private:
    std::map<std::pair<What, std::string>, long long> numbers_;
};
