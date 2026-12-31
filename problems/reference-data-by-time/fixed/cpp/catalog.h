#pragma once

#include <deque>
#include <map>
#include <optional>
#include <string>
#include <unordered_map>

#include "item.h"
#include "resolver.h"
#include "symbols.h"

/// Facts about instruments, at any moment.
class Catalog {
public:
    Catalog() = default;
    Catalog(const Catalog&) = delete;  // items point at each other
    Catalog& operator=(const Catalog&) = delete;

    bool add(const std::string& id, const std::optional<std::string>& parent, long long start);
    bool end(const std::string& id, std::optional<long long> time);
    bool load(const std::string& id, const std::string& field, long long time, const std::optional<std::string>& value,
              int revision);
    bool withdraw(const std::string& id, const std::string& field, long long time, int revision);

    int version() const { return version_; }

    std::optional<std::string> value(const std::string& id, const std::string& field, long long time) const;
    std::optional<std::string> valueAtVersion(const std::string& id, const std::string& field, long long time,
                                              int version) const;
    std::map<std::string, std::string> facts(const std::string& id, long long time) const;
    std::optional<std::string> find(const std::string& symbol, long long time) const;

private:
    bool accept(const std::string& id, const std::string& field, const Fact& fact);
    Item* findItem(const std::string& id) const;

    std::deque<Item> items_;  // in the order added; a deque never moves them
    std::unordered_map<std::string, Item*> byId_;
    Resolver resolver_;
    Symbols symbols_;
    int version_ = 0;
};
