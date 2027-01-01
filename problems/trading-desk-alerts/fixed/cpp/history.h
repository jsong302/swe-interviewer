#pragma once

#include <algorithm>
#include <cstddef>
#include <string>
#include <vector>

/// The names of the alerts that have fired, in order.
class History {
public:
    void add(const std::string& name) { names_.push_back(name); }

    /// Everything after the first `count` names.
    std::vector<std::string> since(int count) const {
        return {names_.begin() + std::min<std::ptrdiff_t>(count, std::ssize(names_)), names_.end()};
    }

private:
    std::vector<std::string> names_;
};
