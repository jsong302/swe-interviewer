#include "ladder.h"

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
    std::vector<Condition*> changed;
    for (const auto& [step, conditions] : steps_) {
        changed.insert(changed.end(), conditions.begin(), conditions.end());
    }
    return changed;
}
