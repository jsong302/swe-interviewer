#include "shutdown.h"

#include <algorithm>
#include <functional>
#include <unordered_set>

std::vector<std::string> Shutdown::stopDependents(const Strategy& strategy, long long now) {
    std::vector<std::string> names;
    for (Strategy* dependent : upDependents(strategy)) {
        dependent->stop();
        journal_.stopped(*dependent, now);
        names.push_back(dependent->name);
    }
    return names;
}

std::vector<Strategy*> Shutdown::upDependents(const Strategy& strategy) {
    std::unordered_set<const Strategy*> seen;
    std::vector<Strategy*> found;
    std::vector<const Strategy*> toVisit{&strategy};
    while (!toVisit.empty()) {
        const Strategy* next = toVisit.back();
        toVisit.pop_back();
        for (Strategy* dependent : registry_.dependentsOf(*next)) {
            if (dependent->isUp() && seen.insert(dependent).second) {
                found.push_back(dependent);
                toVisit.push_back(dependent);
            }
        }
    }
    std::ranges::sort(found, std::greater{}, &Strategy::order);
    return found;
}
