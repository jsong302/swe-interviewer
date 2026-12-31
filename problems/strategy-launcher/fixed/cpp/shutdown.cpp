#include "shutdown.h"

#include <algorithm>
#include <functional>
#include <unordered_set>

namespace {

/// Everything that is up and relies on the strategy, directly or through others. Latest added first.
///
/// What is up has all its needs up, so the search never has to pass through something that is down.
std::vector<Strategy*> upDependents(const Strategy& strategy) {
    std::unordered_set<const Strategy*> seen;
    std::vector<Strategy*> found;
    std::vector<const Strategy*> toVisit{&strategy};
    while (!toVisit.empty()) {
        const Strategy* next = toVisit.back();
        toVisit.pop_back();
        for (Strategy* dependent : next->dependents) {
            if (dependent->isUp() && seen.insert(dependent).second) {
                found.push_back(dependent);
                toVisit.push_back(dependent);
            }
        }
    }
    std::ranges::sort(found, std::greater{}, &Strategy::order);
    return found;
}

}  // namespace

std::vector<std::string> Shutdown::stopDependents(const Strategy& strategy, long long now) {
    return stopAll(upDependents(strategy), now);
}

std::vector<std::string> Shutdown::stopWithDependents(Strategy& strategy, long long now) {
    if (!strategy.isUp()) {
        return {};
    }
    std::vector<Strategy*> affected = upDependents(strategy);
    affected.push_back(&strategy);  // added before everything that relies on it
    return stopAll(affected, now);
}

std::vector<std::string> Shutdown::stopAll(const std::vector<Strategy*>& affected, long long now) {
    std::vector<std::string> names;
    for (Strategy* strategy : affected) {
        if (strategy->state == State::Starting) {
            slots_.giveBack();
        }
        strategy->stop();
        journal_.stopped(*strategy, now);
        names.push_back(strategy->name);
    }
    return names;
}
