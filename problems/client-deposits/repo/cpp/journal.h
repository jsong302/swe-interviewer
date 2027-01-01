#pragma once

#include <algorithm>
#include <cstddef>
#include <string>
#include <utility>
#include <vector>

/// The record of the day.
class Journal {
public:
    void write(std::string line) { lines_.push_back(std::move(line)); }

    /// Everything after the first `count` lines.
    std::vector<std::string> since(int count) const {
        return {lines_.begin() + std::min<std::ptrdiff_t>(count, std::ssize(lines_)), lines_.end()};
    }

private:
    std::vector<std::string> lines_;
};
