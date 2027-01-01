#include "changes.h"

std::set<Alert*, ByNumber> carryOn(const std::vector<Condition*>& start) {
    std::set<Condition*, ByNumber> waiting(start.begin(), start.end());
    std::set<Alert*, ByNumber> alerts;
    while (!waiting.empty()) {
        Condition& condition = **waiting.begin();
        waiting.erase(waiting.begin());
        const Truth before = condition.value();
        if (!condition.update()) {
            continue;
        }
        alerts.insert(condition.alerts.begin(), condition.alerts.end());
        for (const auto& [user, times] : condition.usedBy) {
            user->partChanged(before, condition.value(), times);
            waiting.insert(user);
        }
    }
    return alerts;
}
