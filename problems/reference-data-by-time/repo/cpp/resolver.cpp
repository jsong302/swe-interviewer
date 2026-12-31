#include "resolver.h"

namespace {

std::optional<std::string> lookUp(const Item& item, const std::string& field, long long time) {
    const Item* source = &item;
    while (source != nullptr) {
        const History* history = source->findHistory(field);
        const Fact* fact = history == nullptr ? nullptr : history->at(time);
        if (fact != nullptr && fact->value) {
            return fact->value;
        }
        source = field == kSymbol ? nullptr : source->parent;
    }
    return std::nullopt;
}

}  // namespace

std::optional<std::string> Resolver::value(const Item& item, const std::string& field, long long time) {
    if (!item.lifetime.covers(time)) {
        return std::nullopt;
    }
    Answers& answers = remembered_[{&item, field}];
    auto answer = answers.find(time);
    if (answer == answers.end()) {
        answer = answers.emplace(time, lookUp(item, field, time)).first;
    }
    return answer->second;
}

std::map<std::string, std::string> Resolver::facts(const Item& item, long long time) {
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

void Resolver::changed(const Item& item, const std::string& field) {
    remembered_.erase({&item, field});
}
