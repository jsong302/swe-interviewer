#pragma once

#include <map>
#include <optional>
#include <string>

#include "item.h"

inline const std::string kSymbol = "symbol";

/// Works out the value of a field at a time.
class Resolver {
public:
    std::optional<std::string> value(const Item& item, const std::string& field, long long time) const;
    std::optional<std::string> valueAtVersion(const Item& item, const std::string& field, long long time,
                                              int version) const;

    /// Every field that has a value at a time, whether its own or a parent's.
    std::map<std::string, std::string> facts(const Item& item, long long time) const;
};
