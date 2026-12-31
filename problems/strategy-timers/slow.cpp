// stage: 2
#include <algorithm>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>

class Timers {
public:
    void start(const std::string& strategy, const std::string& name, long long delay) {
        timers_.insert_or_assign(strategy + "/" + name, Timer{clock_ + delay, ++started_});
    }

    bool cancel(const std::string& strategy, const std::string& name) {
        return timers_.erase(strategy + "/" + name) > 0;
    }

    std::vector<std::string> advance(long long now) {
        clock_ = now;
        std::vector<std::tuple<long long, long long, std::string>> due;
        for (const auto& [id, timer] : timers_)
            if (timer.due <= now) due.emplace_back(timer.due, timer.number, id);
        std::sort(due.begin(), due.end());
        std::vector<std::string> fired;
        for (const auto& [at, number, id] : due) {
            timers_.erase(id);
            fired.push_back(id);
        }
        return fired;
    }

private:
    struct Timer {
        long long due, number;
    };

    std::unordered_map<std::string, Timer> timers_;
    long long clock_ = 0, started_ = 0;
};
