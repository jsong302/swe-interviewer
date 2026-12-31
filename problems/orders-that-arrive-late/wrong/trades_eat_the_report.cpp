// stage: 3
#include <algorithm>
#include <array>
#include <deque>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

class MarketReplay {
public:
    explicit MarketReplay(long long delay) : delay_(delay) {}

    void send(long long time, long long id, const std::string& side, long long price, long long size) {
        orders_[id] = {sideOf(side), price, size};
        travelling_.push_back({time + delay_, id, false});
    }

    void cancel(long long time, long long id) { travelling_.push_back({time + delay_, id, true}); }

    void waiting(long long time, const std::string& side, long long price, long long size) {
        deliver(time);
        inFront_[sideOf(side)][price] = size;
    }

    std::vector<long long> trade(long long time, long long price, long long size) {
        deliver(time);
        std::vector<long long> completed;
        for (const Side side : {Buy, Sell}) {
            auto& levels = levels_[side];
            const long long here = rank(side, price);
            while (!levels.empty() && levels.begin()->first < here) {  // the market went through these prices
                for (const auto& [finish, id] : levels.begin()->second.orders) complete(id, completed);
                levels.erase(levels.begin());
            }
            const auto others = inFront_[side].find(price);
            if (others != inFront_[side].end()) others->second = std::max(0LL, others->second - size);
            const auto found = levels.find(here);
            if (found == levels.end()) continue;
            Level& level = found->second;
            level.traded += size;
            while (!level.orders.empty() && level.orders.begin()->first <= level.traded) {
                complete(level.orders.begin()->second, completed);
                level.orders.erase(level.orders.begin());
            }
            if (level.orders.empty()) levels.erase(found);
        }
        std::sort(completed.begin(), completed.end());
        return completed;
    }

    long long filled(long long id) const {
        const Order& order = orders_.at(id);
        if (!order.level) return order.done;
        const long long stillOpen = order.finish - order.level->traded;  // more than its size while others are in front
        return std::max(0LL, order.size - stillOpen);
    }

private:
    enum Side { Buy, Sell };

    /** Our orders at one price on one side. */
    struct Level {
        long long traded = 0;                              // everything that traded at this price since the level was made
        std::set<std::pair<long long, long long>> orders;  // (finish, id)
    };

    /** While an order waits, its level counts the trades. `done` is only up to date once it has left the level. */
    struct Order {
        Side side;
        long long price;
        long long size;
        long long done = 0;
        long long finish = 0;    // it is complete when its level has traded this much
        Level* level = nullptr;  // set while it waits in the market
    };

    struct Arrival {
        long long time;
        long long id;
        bool cancel;
    };

    static Side sideOf(const std::string& side) { return side == "B" ? Buy : Sell; }

    /** Orders with a lower rank are filled earlier: high buy prices and low sell prices. */
    static long long rank(Side side, long long price) { return side == Buy ? -price : price; }

    /** Orders and cancels that reach the market before this moment. */
    void deliver(long long time) {
        while (!travelling_.empty() && travelling_.front().time < time) {
            const Arrival arrival = travelling_.front();
            travelling_.pop_front();
            if (arrival.cancel) stop(arrival.id);
            else join(arrival.id);
        }
    }

    void join(long long id) {
        Order& order = orders_.at(id);
        const auto& reported = inFront_[order.side];
        const auto found = reported.find(order.price);
        const long long others = found == reported.end() ? 0 : found->second;
        order.level = &levels_[order.side][rank(order.side, order.price)];
        order.finish = order.level->traded + others + order.size;
        order.level->orders.emplace(order.finish, id);
    }

    void stop(long long id) {
        Order& order = orders_.at(id);
        if (!order.level) return;
        order.done = filled(id);
        order.level->orders.erase({order.finish, id});
        if (order.level->orders.empty()) levels_[order.side].erase(rank(order.side, order.price));
        order.level = nullptr;
    }

    void complete(long long id, std::vector<long long>& completed) {
        Order& order = orders_.at(id);
        order.done = order.size;
        order.level = nullptr;
        completed.push_back(id);
    }

    long long delay_;
    std::deque<Arrival> travelling_;  // in order of arrival
    std::unordered_map<long long, Order> orders_;
    std::array<std::map<long long, Level>, 2> levels_;                      // by side, then by rank of the price
    std::array<std::unordered_map<long long, long long>, 2> inFront_;  // by side, then by price
};
