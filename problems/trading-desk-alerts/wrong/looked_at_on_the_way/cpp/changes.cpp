#include "changes.h"

std::vector<Alert*> carryOn(const std::vector<Condition*>& start) {
    std::vector<Condition*> waiting(start);
    std::vector<Alert*> fired;
    while (!waiting.empty()) {
        Condition& condition = *waiting.back();
        waiting.pop_back();
        const Truth before = condition.value();
        if (!condition.update()) {
            continue;
        }
        for (Alert* alert : condition.alerts) {
            if (alert->look()) {
                fired.push_back(alert);
            }
        }
        for (const auto& [user, times] : condition.usedBy) {
            user->partChanged(before, condition.value(), times);
            waiting.push_back(user);
        }
    }
    return fired;
}
