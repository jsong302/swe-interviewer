#pragma once

#include <algorithm>
#include <cstddef>
#include <iterator>
#include <string>
#include <vector>

#include "strategy.h"

/// Every command sent to the machines, oldest first.
class Journal {
public:
    void started(const Strategy& strategy, long long now) { write(now, "START", strategy); }
    void stopped(const Strategy& strategy, long long now) { write(now, "STOP", strategy); }

    std::vector<std::string> since(int count) const {
        const auto skipped = std::min<std::ptrdiff_t>(count, std::ssize(entries_));
        return {entries_.begin() + skipped, entries_.end()};
    }

private:
    void write(long long now, const std::string& command, const Strategy& strategy) {
        entries_.push_back(std::to_string(now) + " " + command + " " + strategy.name);
    }

    std::vector<std::string> entries_;
};
