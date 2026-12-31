// stage: 3
#include <compare>
#include <map>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

/** One order for everybody; a pause takes the strategy's timers out and a resume puts them back. */
class Timers {
public:
    void start(const std::string& strategy, const std::string& name, long long delay) {
        cancel(strategy, name);
        const bool held = paused_.contains(strategy);
        const Turn turn{held ? delay : clock_ + delay, ++started_};
        timers_[strategy].emplace(name, turn);
        if (!held) queue_.emplace(turn, std::pair(strategy, name));
    }

    bool cancel(const std::string& strategy, const std::string& name) {
        auto& mine = timers_[strategy];
        const auto found = mine.find(name);
        if (found == mine.end()) return false;
        if (!paused_.contains(strategy)) queue_.erase(found->second);
        mine.erase(found);
        return true;
    }

    void pause(const std::string& strategy) {
        if (!paused_.insert(strategy).second) return;
        for (auto& [name, turn] : timers_[strategy]) {
            queue_.erase(turn);
            turn.due -= clock_;
        }
    }

    void resume(const std::string& strategy) {
        if (paused_.erase(strategy) == 0) return;
        for (auto& [name, turn] : timers_[strategy]) {
            turn.due += clock_;
            queue_.emplace(turn, std::pair(strategy, name));
        }
    }

    std::vector<std::string> advance(long long now) {
        clock_ = now;
        std::vector<std::string> fired;
        while (!queue_.empty() && queue_.begin()->first.due <= now) {
            const auto [strategy, name] = queue_.begin()->second;
            cancel(strategy, name);
            fired.push_back(strategy + "/" + name);
        }
        return fired;
    }

private:
    struct Turn {
        long long due, number;
        auto operator<=>(const Turn&) const = default;
    };

    std::unordered_map<std::string, std::unordered_map<std::string, Turn>> timers_;
    std::map<Turn, std::pair<std::string, std::string>> queue_;
    std::unordered_set<std::string> paused_;
    long long clock_ = 0, started_ = 0;
};
