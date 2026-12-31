// stage: 2
#include <algorithm>
#include <array>
#include <list>
#include <string>
#include <unordered_map>
#include <vector>

class SmallExchange {
public:
    using Trade = std::array<long long, 3>;

    std::vector<Trade> submit(long long id, const std::string& side, long long price, long long size) {
        const bool buy = side == "B";
        auto& others = buy ? sells_ : buys_;
        std::vector<Trade> trades;
        while (size > 0 && !others.empty()) {
            const auto best = std::min_element(others.begin(), others.end(), [&](const auto& a, const auto& b) {
                return buy ? a.first < b.first : a.first > b.first;
            });
            if (buy ? best->first > price : best->first < price) break;
            const auto first = best->second.begin();
            const long long traded = std::min(size, first->size);
            trades.push_back({first->id, first->price, traded});
            size -= traded;
            first->size -= traded;
            if (first->size == 0) cancel(first->id);
        }
        if (size > 0) {
            auto& line = (buy ? buys_ : sells_)[price];
            places_[id] = line.insert(line.end(), {id, buy, price, size});
        }
        return trades;
    }

    long long cancel(long long id) {
        const auto found = places_.find(id);
        if (found == places_.end()) return 0;
        const auto place = found->second;
        const Order order = *place;
        places_.erase(found);
        auto& book = order.buy ? buys_ : sells_;
        auto& line = book[order.price];
        line.erase(place);
        if (line.empty()) book.erase(order.price);
        return order.size;
    }

    std::vector<Trade> change(long long id, long long price, long long size) {
        const auto found = places_.find(id);
        if (found == places_.end()) return {};
        Order& order = *found->second;
        if (price == order.price && size <= order.size) {
            order.size = size;
            return {};
        }
        const bool buy = order.buy;
        cancel(id);
        return submit(id, buy ? "B" : "S", price, size);
    }

private:
    struct Order {
        long long id;
        bool buy;
        long long price, size;
    };

    std::unordered_map<long long, std::list<Order>> buys_, sells_;  // by price
    std::unordered_map<long long, std::list<Order>::iterator> places_;
};
