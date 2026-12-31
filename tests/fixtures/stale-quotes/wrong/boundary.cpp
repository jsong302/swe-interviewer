// stage: 1
#include <list>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

class StaleQuotes {
public:
    explicit StaleQuotes(long long maxAge) : maxAge_(maxAge) {}

    void onQuote(const std::string& symbol, long long time) {
        remove(symbol);
        byAge_.emplace_back(symbol, time);
        where_[symbol] = std::prev(byAge_.end());
    }

    std::vector<std::string> stale(long long now) const {
        std::vector<std::string> out;
        for (const auto& [symbol, time] : byAge_) {
            if (now - time < maxAge_) break;
            out.push_back(symbol);
        }
        return out;
    }

    bool remove(const std::string& symbol) {
        const auto found = where_.find(symbol);
        if (found == where_.end()) return false;
        byAge_.erase(found->second);
        where_.erase(found);
        return true;
    }

private:
    using Quotes = std::list<std::pair<std::string, long long>>;
    long long maxAge_;
    Quotes byAge_;  // oldest first
    std::unordered_map<std::string, Quotes::iterator> where_;
};
