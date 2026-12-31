// stage: 2
#include <algorithm>
#include <map>
#include <string>
#include <utility>
#include <vector>

class StaleQuotes {
public:
    explicit StaleQuotes(long long maxAge) : maxAge_(maxAge) {}
    void onQuote(const std::string& symbol, long long time) { seen_[symbol] = {time, ++count_}; }
    bool remove(const std::string& symbol) { return seen_.erase(symbol) > 0; }
    std::vector<std::string> stale(long long now) const {
        std::vector<std::pair<std::pair<long long, long long>, std::string>> old;
        for (const auto& [symbol, at] : seen_)
            if (now - at.first > maxAge_) old.emplace_back(at, symbol);
        std::sort(old.begin(), old.end());
        std::vector<std::string> out;
        for (auto& x : old) out.push_back(x.second);
        return out;
    }

private:
    long long maxAge_, count_ = 0;
    std::map<std::string, std::pair<long long, long long>> seen_;
};
