// stage: 2
#include <deque>
#include <string>

class OrderGate {
public:
    OrderGate(long long window, long long traderLimit, long long firmLimit)
        : window_(window), traderLimit_(traderLimit), firmLimit_(firmLimit) {}

    bool submit(long long time, const std::string& trader, long long value) {
        while (!accepted_.empty() && accepted_.front().time + window_ <= time) accepted_.pop_front();
        long long firm = value, mine = value;
        for (const Order& order : accepted_) {
            firm += order.value;
            if (order.trader == trader) mine += order.value;
        }
        if (firm > firmLimit_ || mine > traderLimit_) return false;
        accepted_.push_back({time, trader, value});
        return true;
    }

private:
    struct Order {
        long long time;
        std::string trader;
        long long value;
    };

    long long window_, traderLimit_, firmLimit_;
    std::deque<Order> accepted_;
};
