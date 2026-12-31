#include "resolver.h"

namespace {

/// `inForce` picks the record to use from a history, or null.
template <typename InForce>
std::optional<std::string> lookUp(const Item& item, const std::string& field, InForce inForce) {
    const Item* source = &item;
    while (source != nullptr) {
        const History* history = source->findHistory(field);
        const Fact* fact = history == nullptr ? nullptr : inForce(*history);
        if (fact != nullptr && fact->value) {
            return fact->value;
        }
        source = field == kSymbol ? nullptr : source->parent;
    }
    return std::nullopt;
}

}  // namespace

std::optional<std::string> Resolver::value(const Item& item, const std::string& field, long long time) const {
    if (!item.lifetime.covers(time)) {
        return std::nullopt;
    }
    return lookUp(item, field, [time](const History& history) { return history.at(time); });
}

std::optional<std::string> Resolver::valueAtVersion(const Item& item, const std::string& field, long long time,
                                                    int version) const {
    if (!item.lifetime.covered(time, version)) {
        return std::nullopt;
    }
    return lookUp(item, field, [=](const History& history) { return history.atVersion(time, version); });
}

std::map<std::string, std::string> Resolver::facts(const Item& item, long long time) const {
    std::map<std::string, std::string> values;
    for (const Item* source = &item; source != nullptr; source = source->parent) {
        for (const auto& [field, history] : source->histories()) {
            if (const auto found = value(item, field, time)) {
                values.emplace(field, *found);
            }
        }
    }
    return values;
}
