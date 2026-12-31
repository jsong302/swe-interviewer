#pragma once

#include <variant>

enum class Side { bid, ask };

/// The size at one price has changed.
struct LevelUpdate {
    long long number;
    Side side;
    long long price;
    long long size;  // the new total at this price, 0 when nothing is left
};

/// Every order of the channel is gone.
struct Clear {
    long long number;
};

/// What an exchange sends on a channel.
using Message = std::variant<LevelUpdate, Clear>;

inline long long number_of(const Message& message) {
    return std::visit([](const auto& m) { return m.number; }, message);
}
