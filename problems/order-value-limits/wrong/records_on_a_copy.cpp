// stage: 1
#include <algorithm>
#include <deque>
#include <string>
#include <unordered_map>

class OrderGate {
public:
    OrderGate(long long window, long long traderLimit, long long firmLimit)
        : window_(window), traderLimit_(traderLimit), firmLimit_(firmLimit), firm_(window, firmLimit) {}

    bool submit(long long time, const std::string& trader, long long value) {
        if (earliest(time, trader, value) != time) return false;
        firm_.add(time, value);
        auto mine = windowOf(trader);
        mine.add(time, value);
        return true;
    }

    long long earliest(long long time, const std::string& trader, long long value) {
        if (value > std::min(traderLimit_, firmLimit_)) return -1;
        return std::max(firm_.earliest(time, value), windowOf(trader).earliest(time, value));
    }

private:
    /** Accepted value over the last `length` ms, held against one limit. */
    class Window {
    public:
        Window(long long length, long long limit) : length_(length), limit_(limit) {}

        void add(long long now, long long value) {
            total_ += value;
            live_.push_back({now, total_});
        }

        /** The first time from `now` on when `value` fits. It must not exceed the limit itself. */
        long long earliest(long long now, long long value) {
            while (!live_.empty() && live_.front().time + length_ <= now) {
                expired_ = live_.front().totalSoFar;
                live_.pop_front();
            }
            const long long mustExpire = total_ + value - limit_;
            if (mustExpire <= expired_) return now;
            const auto lastToGo = std::partition_point(
                live_.begin(), live_.end(), [&](const Accepted& order) { return order.totalSoFar < mustExpire; });
            return lastToGo->time + length_;
        }

    private:
        struct Accepted {
            long long time;
            long long totalSoFar;  // everything accepted up to and including this order
        };

        long long length_;
        long long limit_;
        std::deque<Accepted> live_;  // the orders that still count, oldest first
        long long total_ = 0;        // value accepted since the start
        long long expired_ = 0;      // the part of it that no longer counts
    };

    Window& windowOf(const std::string& trader) {
        return traders_.try_emplace(trader, window_, traderLimit_).first->second;
    }

    long long window_;
    long long traderLimit_;
    long long firmLimit_;
    Window firm_;
    std::unordered_map<std::string, Window> traders_;
};
