#pragma once

#include <string>
#include <utility>
#include <vector>

enum class Arrival { next, after_gap, old };

/// Follows the message numbers of one channel.
class Channel {
public:
    void add(std::string symbol) { symbols_.push_back(std::move(symbol)); }
    const std::vector<std::string>& symbols() const { return symbols_; }

    /// The highest number that never came.
    long long last_missing() const { return last_missing_; }

    Arrival arrive(long long number) {
        if (number <= last_) return Arrival::old;
        const bool after_gap = number > last_ + 1;
        if (after_gap) last_missing_ = number - 1;
        last_ = number;
        return after_gap ? Arrival::after_gap : Arrival::next;
    }

private:
    std::vector<std::string> symbols_;
    long long last_ = 0;
    long long last_missing_ = 0;
};
