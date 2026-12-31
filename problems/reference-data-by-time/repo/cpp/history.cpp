#include "history.h"

bool History::load(const Fact& fact) {
    if (!isNewer(fact.time, fact.revision)) {
        return false;
    }
    facts_.insert_or_assign(fact.time, fact);
    return true;
}

bool History::withdraw(long long time, int revision) {
    if (!isNewer(time, revision)) {
        return false;
    }
    facts_.erase(time);
    return true;
}

const Fact* History::at(long long time) const {
    const Fact* latest = nullptr;
    for (const auto& [start, fact] : facts_) {
        if (start <= time && (latest == nullptr || start > latest->time)) {
            latest = &fact;
        }
    }
    return latest;
}

bool History::isNewer(long long time, int revision) const {
    const auto current = facts_.find(time);
    return current == facts_.end() || revision > current->second.revision;
}
