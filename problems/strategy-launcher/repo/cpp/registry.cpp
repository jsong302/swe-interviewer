#include "registry.h"

#include <algorithm>
#include <utility>

Strategy* Registry::add(const std::string& name, const std::vector<std::string>& needs) {
    std::vector<const Strategy*> found;
    for (const std::string& need : needs) {
        found.push_back(find(need));
    }
    if (byName_.contains(name) || std::count(found.begin(), found.end(), nullptr) > 0) {
        return nullptr;
    }
    const int order = static_cast<int>(strategies_.size());
    Strategy& strategy = strategies_.emplace_back(name, order, std::move(found));
    byName_[name] = &strategy;
    return &strategy;
}

Strategy* Registry::find(const std::string& name) const {
    const auto found = byName_.find(name);
    return found == byName_.end() ? nullptr : found->second;
}

std::vector<Strategy*> Registry::dependentsOf(const Strategy& strategy) {
    std::vector<Strategy*> found;
    for (Strategy& other : strategies_) {
        if (std::ranges::find(other.needs, &strategy) != other.needs.end()) {
            found.push_back(&other);
        }
    }
    return found;
}
