// stage: 2
#include <algorithm>
#include <array>
#include <limits>
#include <list>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>

class SmallExchange {
public:
    using Trade = std::array<long long, 3>;  // id of the waiting order, price, size

    std::vector<Trade> submit(long long id, const std::string& side, long long price, long long size) {
        return enter({id, sideOf(side), price, std::numeric_limits<long long>::max(), size});
    }

    std::vector<Trade> submitPart(long long id, const std::string& side, long long price, long long size, long long show) {
        return enter({id, sideOf(side), price, show, size});
    }

    long long cancel(long long id) {
        const auto found = waiting_.find(id);
        if (found == waiting_.end()) return 0;
        const long long left = found->second->left;
        leave(found->second);
        return left;
    }

    std::vector<Trade> change(long long id, long long price, long long size) {
        const auto found = waiting_.find(id);
        if (found == waiting_.end()) return {};
        Order& order = *found->second;
        if (price == order.price && size <= order.first) {
            order.left = size;
            order.visible = std::min(order.show, size);
            return {};
        }
        Order again = order;
        again.price = price;
        again.left = size;
        leave(found->second);
        return enter(again);
    }

private:
    enum Side { Buy, Sell };

    struct Order {
        long long id;
        Side side;
        long long price;
        long long show;         // most that may be visible at one time
        long long left;         // everything still to trade, visible or not
        long long visible = 0;
        long long first = 0;
    };

    using Line = std::list<Order>;  // the orders at one price, longest waiting first
    using Place = Line::iterator;   // stays valid while other orders come and go

    static Side sideOf(const std::string& side) { return side == "B" ? Buy : Sell; }

    /** Orders with the lowest rank trade first. */
    static long long rank(Side side, long long price) { return side == Buy ? -price : price; }

    std::vector<Trade> enter(Order order) {
        const Side otherSide = order.side == Buy ? Sell : Buy;
        auto& others = lines_[otherSide];
        const long long worstRank = rank(otherSide, order.price);
        std::vector<Trade> trades;
        while (order.left > 0 && !others.empty() && others.begin()->first <= worstRank) {
            Line& line = others.begin()->second;
            const Place first = line.begin();
            const long long traded = std::min(order.left, first->visible);
            trades.push_back({first->id, first->price, traded});
            order.left -= traded;
            take(line, first, traded);
        }
        if (order.left > 0) {
            order.visible = std::min(order.show, order.left);
            order.first = order.left;
            Line& line = lines_[order.side][rank(order.side, order.price)];
            waiting_[order.id] = line.insert(line.end(), order);
        }
        return trades;
    }

    void take(Line& line, Place order, long long traded) {
        order->left -= traded;
        order->visible -= traded;
        if (order->visible > 0) return;
        if (order->left == 0) {
            leave(order);
        } else {
            order->visible = std::min(order->show, order->left);
            line.splice(line.end(), line, order);  // the next part starts at the back
        }
    }

    void leave(Place order) {
        auto& lines = lines_[order->side];
        const auto line = lines.find(rank(order->side, order->price));
        waiting_.erase(order->id);
        line->second.erase(order);
        if (line->second.empty()) lines.erase(line);
    }

    std::array<std::map<long long, Line>, 2> lines_;  // by side, then by rank of the price
    std::unordered_map<long long, Place> waiting_;    // by id
};
