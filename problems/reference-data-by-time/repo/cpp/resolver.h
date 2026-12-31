#pragma once

#include <map>
#include <optional>
#include <string>
#include <unordered_map>
#include <utility>

#include "item.h"

inline const std::string kSymbol = "symbol";

/// Works out the value of a field at a time.
///
/// Systems ask for the same few facts all day, so answers are remembered until the field changes.
class Resolver {
public:
    std::optional<std::string> value(const Item& item, const std::string& field, long long time);

    /// Every field that has a value at a time, whether its own or a parent's.
    std::map<std::string, std::string> facts(const Item& item, long long time);

    /// Must be called after each change to an item's records.
    void changed(const Item& item, const std::string& field);

private:
    using Answers = std::unordered_map<long long, std::optional<std::string>>;

    std::map<std::pair<const Item*, std::string>, Answers> remembered_;
};
