// stage: 2
#include <algorithm>
#include <map>
#include <unordered_map>
#include <utility>
#include <vector>

/** Keeps the trades of each slot in order of time and goes through them when somebody asks for a bar. */
class PriceBars {
public:
    PriceBars(long long slotLength, int slots) : slotLength_(slotLength) {}

    void onTrade(long long id, long long time, long long price, long long size) {
        slots_[static_cast<int>(time / slotLength_)][{time, arrived_}] = {price, size};
        places_[id] = {time, arrived_++};
    }

    bool cancel(long long id) {
        const auto place = places_.find(id);
        if (place == places_.end()) return false;
        slots_[static_cast<int>(place->second.first / slotLength_)].erase(place->second);
        places_.erase(place);
        return true;
    }

    std::vector<long long> bar(int slot) {
        const Trades& trades = slots_[slot];
        if (trades.empty()) return {};
        const long long open = trades.begin()->second.price;
        std::vector<long long> bar{open, open, open, trades.rbegin()->second.price, 0};
        for (const auto& [place, trade] : trades) {
            bar[1] = std::max(bar[1], trade.price);
            bar[2] = std::min(bar[2], trade.price);
            bar[4] += trade.size;
        }
        return bar;
    }

private:
    struct Trade {
        long long price, size;
    };
    using Place = std::pair<long long, long long>;  // time, order of arrival
    using Trades = std::map<Place, Trade>;

    long long slotLength_, arrived_ = 0;
    std::unordered_map<int, Trades> slots_;
    std::unordered_map<long long, Place> places_;
};
