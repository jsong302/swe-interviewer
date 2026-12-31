// stage: 3
#include <algorithm>
#include <list>
#include <string>
#include <unordered_map>
#include <utility>

class OrderGate {
public:
    OrderGate(long long window, long long traderLimit, long long firmLimit)
        : length_(window), traderLimit_(traderLimit), firmLimit_(firmLimit) {}

    bool submit(long long time, const std::string& trader, long long value) {
        if (earliest(time, trader, value) != time) return false;
        for (Window* w : {&firm_, &traders_[trader]}) {
            w->live.emplace_back(time, value);
            w->used += value;
        }
        return true;
    }

    long long earliest(long long time, const std::string& trader, long long value) {
        if (value > std::min(traderLimit_, firmLimit_)) return -1;
        return std::max(wait(firm_, firmLimit_, time, value), wait(traders_[trader], traderLimit_, time, value));
    }

private:
    struct Window {
        std::list<std::pair<long long, long long>> live;  // time and value, oldest first
        long long used = 0;
    };

    long long wait(Window& w, long long limit, long long time, long long value) const {
        while (!w.live.empty() && w.live.front().first + length_ <= time) {
            w.used -= w.live.front().second;
            w.live.pop_front();
        }
        long long left = w.used + value;
        if (left <= limit) return time;
        for (const auto& [at, size] : w.live) {
            left -= size;
            if (left <= limit) return at + length_;
        }
        return -1;
    }

    long long length_, traderLimit_, firmLimit_;
    Window firm_;
    std::unordered_map<std::string, Window> traders_;
};
