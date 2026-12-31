#include <algorithm>
#include <queue>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>

/** Orders that end by themselves at a given time. Times are in milliseconds. */
class OrderDesk {
public:
    bool place(const std::string& id, long long qty, long long endsAt, long long now) {
        if (endsAt <= now) return false;
        placed_++;
        orders_[id] = Order{placed_, qty, endsAt};
        openQty_ += qty;
        timers_.push(Timer{endsAt, placed_, id});
        return true;
    }

    bool amend(const std::string& id, long long endsAt, long long now) {
        Order* order = live(id, now);
        if (!order || endsAt <= now) return false;
        if (endsAt < order->endsAt) timers_.push(Timer{endsAt, order->number, id});
        order->endsAt = endsAt;
        return true;
    }

    long long fill(const std::string& id, long long qty, long long now) {
        Order* order = live(id, now);
        if (!order) return 0;
        const long long filled = std::min(qty, order->qty);
        order->qty -= filled;
        openQty_ -= filled;
        if (order->qty == 0) orders_.erase(id);
        return filled;
    }

    bool cancel(const std::string& id, long long now) {
        const Order* order = live(id, now);
        if (!order) return false;
        openQty_ -= order->qty;
        orders_.erase(id);
        return true;
    }

    std::vector<std::string> expire(long long now) {
        std::vector<std::string> ended;
        while (!timers_.empty() && timers_.top().time <= now) {
            const Timer timer = timers_.top();
            timers_.pop();
            const auto found = orders_.find(timer.id);
            if (found == orders_.end()) continue;
            const Order& order = found->second;
            if (order.endsAt > timer.time) {
                timers_.push(Timer{order.endsAt, timer.number, timer.id});
                continue;
            }
            openQty_ -= order.qty;
            orders_.erase(found);
            ended.push_back(timer.id);
        }
        return ended;
    }

    long long openQuantity() const { return openQty_; }

private:
    struct Order {
        long long number;
        long long qty;
        long long endsAt;
    };

    struct Timer {
        long long time;
        long long number;
        std::string id;
    };

    struct RingsLater {
        bool operator()(const Timer& a, const Timer& b) const {
            return std::tie(a.time, a.number) > std::tie(b.time, b.number);
        }
    };

    Order* live(const std::string& id, long long now) {
        const auto found = orders_.find(id);
        return found != orders_.end() && now < found->second.endsAt ? &found->second : nullptr;
    }

    std::unordered_map<std::string, Order> orders_;
    std::priority_queue<Timer, std::vector<Timer>, RingsLater> timers_;  // the next to ring is on top
    long long placed_ = 0;
    long long openQty_ = 0;
};
