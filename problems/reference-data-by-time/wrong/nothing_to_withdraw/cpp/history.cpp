#include "history.h"

#include <algorithm>

bool History::accept(const Fact& fact) {
    if (fact.withdrawn && !accepted_.contains(fact.time)) {
        return false;
    }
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
    const auto found = current_.lower_bound(time);
    return found == current_.end() ? nullptr : &found->second;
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
