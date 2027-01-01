#include "ladder.h"

#include <algorithm>
#include <utility>

void Ladder::add(long long step, Condition& condition) { steps_[step].insert(&condition); }

void Ladder::remove(long long step, Condition& condition) {
    const auto there = steps_.find(step);
    there->second.erase(&condition);
    if (there->second.empty()) {
        steps_.erase(there);
    }
}

std::vector<Condition*> Ladder::moveTo(std::optional<long long> number) {
    const std::optional<long long> before = std::exchange(number_, number);
    if (before == number) {
        return {};
    }
    auto first = steps_.cbegin();
    auto last = steps_.cend();
    if (before && number) {
        first = steps_.upper_bound(std::min(*before, *number));
        last = steps_.upper_bound(std::max(*before, *number));
    }
    std::vector<Condition*> changed;
    for (; first != last; ++first) {
        changed.insert(changed.end(), first->second.begin(), first->second.end());
    }
    return changed;
}
