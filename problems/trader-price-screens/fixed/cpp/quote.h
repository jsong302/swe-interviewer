#pragma once

#include <optional>
#include <string>

struct Level {
    long long price;
    long long size;

    bool operator==(const Level&) const = default;
};

/// What a screen shows for one symbol.
struct Quote {
    std::string symbol;
    bool sure = false;
    std::optional<Level> bid;
    std::optional<Level> ask;

    bool operator==(const Quote&) const = default;

    std::string text() const {
        return sure ? symbol + " " + text_of(bid) + " " + text_of(ask) : symbol + " UNSURE";
    }

private:
    static std::string text_of(const std::optional<Level>& level) {
        return level ? std::to_string(level->size) + "@" + std::to_string(level->price) : "-";
    }
};
