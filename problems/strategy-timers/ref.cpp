#include <compare>
#include <map>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

class Timers {
public:
    Timers() = default;
    Timers(const Timers&) = delete;  // nextUp_ points into strategies_
    Timers& operator=(const Timers&) = delete;

    void start(const std::string& strategy, const std::string& name, long long delay) {
        Strategy& s = strategyOf(strategy);
        s.remove(name);
        s.add(name, {s.privateTime(clock_) + delay, ++started_});
        relist(s);
    }

    bool cancel(const std::string& strategy, const std::string& name) {
        const auto found = strategies_.find(strategy);
        if (found == strategies_.end() || !found->second.remove(name)) return false;
        relist(found->second);
        return true;
    }

    void pause(const std::string& strategy) {
        Strategy& s = strategyOf(strategy);
        if (s.pausedAt) return;
        s.pausedAt = clock_;
        relist(s);
    }

    void resume(const std::string& strategy) {
        const auto found = strategies_.find(strategy);
        if (found == strategies_.end() || !found->second.pausedAt) return;
        Strategy& s = found->second;
        s.behind += clock_ - *s.pausedAt;
        s.pausedAt.reset();
        relist(s);
    }

    std::vector<std::string> advance(long long now) {
        clock_ = now;
        std::vector<std::string> fired;
        while (!nextUp_.empty() && nextUp_.begin()->first.due <= now) {
            Strategy& s = *nextUp_.begin()->second;
            const std::string timer = s.byDue.begin()->second;  // a copy, because remove() destroys it
            s.remove(timer);
            relist(s);
            fired.push_back(s.name + "/" + timer);
        }
        return fired;
    }

private:
    /** When a timer fires. The start number settles ties and is never used twice. */
    struct Turn {
        long long due;
        long long number;
        auto operator<=>(const Turn&) const = default;
    };

    /** One strategy's timers, on a private clock that stops while it is paused. */
    struct Strategy {
        std::string name;
        std::unordered_map<std::string, Turn> byName;
        std::map<Turn, std::string> byDue;  // the same timers, due times on the private clock
        std::optional<long long> pausedAt;  // shared time of the pause
        long long behind = 0;               // how far the private clock is behind the shared one
        std::optional<Turn> listed;         // its entry in nextUp_

        long long privateTime(long long clock) const { return pausedAt.value_or(clock) - behind; }

        void add(const std::string& timer, Turn turn) {
            byName.emplace(timer, turn);
            byDue.emplace(turn, timer);
        }

        bool remove(const std::string& timer) {
            const auto found = byName.find(timer);
            if (found == byName.end()) return false;
            byDue.erase(found->second);
            byName.erase(found);
            return true;
        }

        /** Its next timer in shared time, if one can fire. */
        std::optional<Turn> next() const {
            if (pausedAt || byDue.empty()) return std::nullopt;
            const Turn first = byDue.begin()->first;
            return Turn{first.due + behind, first.number};
        }
    };

    Strategy& strategyOf(const std::string& name) {
        Strategy& s = strategies_[name];
        if (s.name.empty()) s.name = name;
        return s;
    }

    /** Brings nextUp_ up to date. Every change to a strategy ends here. */
    void relist(Strategy& s) {
        const auto next = s.next();
        if (next == s.listed) return;
        if (s.listed) nextUp_.erase(*s.listed);
        if (next) nextUp_.emplace(*next, &s);
        s.listed = next;
    }

    std::unordered_map<std::string, Strategy> strategies_;  // its elements never move
    std::map<Turn, Strategy*> nextUp_;                      // the next timer of each strategy that can fire
    long long clock_ = 0;
    long long started_ = 0;
};
