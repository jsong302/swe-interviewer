// stage: 2
#include <algorithm>
#include <deque>
#include <list>
#include <string>
#include <unordered_map>
#include <vector>

class MarketReplay {
public:
    explicit MarketReplay(long long delay) : delay_(delay) {}

    void send(long long time, long long id, const std::string& side, long long price, long long size) {
        orders_[id] = {id, side == "B", price, size, 0};
        travelling_.push_back({time + delay_, id, false});
    }

    void cancel(long long time, long long id) { travelling_.push_back({time + delay_, id, true}); }

    std::vector<long long> trade(long long time, long long price, long long size) {
        for (; !travelling_.empty() && travelling_.front().time < time; travelling_.pop_front()) {
            Order* order = &orders_.at(travelling_.front().id);
            if (travelling_.front().cancel) live_.remove(order);
            else live_.push_back(order);
        }
        std::vector<long long> completed;
        live_.remove_if([&](Order* order) {
            if (price == order->price) order->filled = std::min(order->size, order->filled + size);
            else if (order->buy ? price < order->price : price > order->price) order->filled = order->size;
            if (order->filled < order->size) return false;
            completed.push_back(order->id);
            return true;
        });
        std::sort(completed.begin(), completed.end());
        return completed;
    }

    long long filled(long long id) const { return orders_.at(id).filled; }

private:
    struct Order {
        long long id;
        bool buy;
        long long price, size, filled;
    };

    struct Arrival {
        long long time, id;
        bool cancel;
    };

    long long delay_;
    std::deque<Arrival> travelling_;
    std::unordered_map<long long, Order> orders_;
    std::list<Order*> live_;
};
