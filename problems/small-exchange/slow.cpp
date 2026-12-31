// stage: 2
#include <algorithm>
#include <array>
#include <deque>
#include <map>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

class SmallExchange {
public:
    using Trade = std::array<long long, 3>;

    std::vector<Trade> submit(long long id, const std::string& side, long long price, long long size) {
        const bool buy = side == "B";
        auto& others = books_[buy ? "S" : "B"];
        std::vector<Trade> trades;
        while (size > 0 && !others.empty()) {
            const auto best = buy ? others.begin() : std::prev(others.end());
            if (buy ? best->first > price : best->first < price) break;
            Order& first = best->second.front();
            const long long traded = std::min(size, first.size);
            trades.push_back({first.id, best->first, traded});
            size -= traded;
            first.size -= traded;
            if (first.size == 0) cancel(first.id);
        }
        if (size > 0) {
            where_[id] = {side, price};
            books_[side][price].push_back({id, size});
        }
        return trades;
    }

    long long cancel(long long id) {
        const auto found = where_.find(id);
        if (found == where_.end()) return 0;
        const auto [side, price] = found->second;
        where_.erase(found);
        auto& line = books_[side][price];
        const auto order = place(line, id);
        const long long size = order->size;
        line.erase(order);
        if (line.empty()) books_[side].erase(price);
        return size;
    }

    std::vector<Trade> change(long long id, long long price, long long size) {
        const auto found = where_.find(id);
        if (found == where_.end()) return {};
        const auto [side, old] = found->second;
        Order& order = *place(books_[side][old], id);
        if (price == old && size <= order.size) {
            order.size = size;
            return {};
        }
        cancel(id);
        return submit(id, side, price, size);
    }

private:
    struct Order {
        long long id, size;
    };

    static std::deque<Order>::iterator place(std::deque<Order>& line, long long id) {
        return std::find_if(line.begin(), line.end(), [&](const Order& o) { return o.id == id; });
    }

    std::map<std::string, std::map<long long, std::deque<Order>>> books_;
    std::unordered_map<long long, std::pair<std::string, long long>> where_;
};
