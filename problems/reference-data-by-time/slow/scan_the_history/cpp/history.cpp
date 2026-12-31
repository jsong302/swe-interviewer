#include "history.h"

#include <algorithm>

bool History::accept(const Fact& fact) {
    std::vector<Fact>& earlier = accepted_[fact.time];
    if (!earlier.empty() && fact.revision <= earlier.back().revision) {
        return false;
    }
    earlier.push_back(fact);
    if (fact.withdrawn) {
        current_.erase(fact.time);
    } else {
        current_.insert_or_assign(fact.time, fact);
    }
    return true;
}

const Fact* History::at(long long time) const {
    const Fact* latest = nullptr;
    for (const auto& [start, fact] : current_) {
        if (start <= time && (latest == nullptr || start > latest->time)) {
            latest = &fact;
        }
    }
    return latest;
}

const Fact* History::atVersion(long long time, int version) const {
    for (auto it = accepted_.lower_bound(time); it != accepted_.end(); ++it) {
        const std::vector<Fact>& messages = it->second;
        const auto known = std::find_if(messages.rbegin(), messages.rend(),
                                        [version](const Fact& message) { return message.version <= version; });
        if (known != messages.rend() && !known->withdrawn) {
            return &*known;
        }
    }
    return nullptr;
}
