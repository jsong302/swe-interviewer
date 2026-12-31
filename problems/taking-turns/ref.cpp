#include <bit>
#include <cstddef>
#include <functional>
#include <queue>
#include <string>
#include <utility>
#include <vector>

namespace {

/// Which order numbers are open. Counting, finding and closing all take logarithmic time.
class OpenOrders {
public:
    explicit OpenOrders(std::size_t size) : tree_(size + 1) {}

    int count() const { return count_; }
    void add(std::size_t number) { change(number, +1); }
    void remove(std::size_t number) { change(number, -1); }

    /// How many open orders have this number or a lower one.
    int upTo(std::size_t number) const {
        int total = 0;
        for (; number > 0; number &= number - 1) total += tree_[number];
        return total;
    }

    /// The number of the nth open order, counting from 1.
    std::size_t nth(int n) const {
        std::size_t number = 0;
        for (std::size_t step = std::bit_floor(tree_.size()); step > 0; step /= 2) {
            if (number + step < tree_.size() && tree_[number + step] < n) {
                number += step;
                n -= tree_[number];
            }
        }
        return number + 1;
    }

private:
    void change(std::size_t number, int by) {
        count_ += by;
        for (; number < tree_.size(); number += number & (~number + 1)) tree_[number] += by;
    }

    std::vector<int> tree_;
    int count_ = 0;
};

struct Order {
    long long lots;
    long long joined;  // the round in which it arrived
    long long filled = 0;
    bool open = true;
};

}  // namespace

std::vector<long long> fills(const std::vector<std::string>& kinds, const std::vector<long long>& values) {
    using Turn = std::pair<long long, std::size_t>;  // round, order number
    std::priority_queue<Turn, std::vector<Turn>, std::greater<>> completions;  // when each order will get its final lot

    std::vector<Order> orders;  // order n is at n - 1
    OpenOrders open(kinds.size());
    long long round = 0;
    std::size_t last = 0;  // the order that got the latest lot

    const auto received = [&](std::size_t number) { return round - orders[number - 1].joined + (number <= last ? 1 : 0); };
    const auto close = [&](std::size_t number, long long filled) {
        orders[number - 1].filled = filled;
        orders[number - 1].open = false;
        open.remove(number);
    };

    const auto trade = [&](long long left) {
        while (left > 0 && open.count() > 0) {
            const auto [finalRound, number] = completions.top();
            if (!orders[number - 1].open) {  // cancelled earlier
                completions.pop();
                continue;
            }
            const long long served = open.upTo(last);
            const long long needed = (finalRound - round) * open.count() + open.upTo(number) - served;
            if (needed > left) {  // nobody completes, so the turns are regular
                const long long turns = served + left - 1;
                round += turns / open.count();
                last = open.nth(static_cast<int>(turns % open.count()) + 1);
                return;
            }
            completions.pop();
            left -= needed;
            round = finalRound;
            last = number;
            close(number, orders[number - 1].lots);
        }
    };

    for (std::size_t i = 0; i < kinds.size(); ++i) {
        const long long value = values[i];
        if (kinds[i] == "ORDER") {
            orders.push_back({.lots = value, .joined = round});
            open.add(orders.size());
            completions.emplace(round + value - 1, orders.size());
        } else if (kinds[i] == "CANCEL") {
            const auto number = static_cast<std::size_t>(value);
            if (orders[number - 1].open) close(number, received(number));
        } else {
            trade(value);
        }
    }

    std::vector<long long> result;
    result.reserve(orders.size());
    for (std::size_t number = 1; number <= orders.size(); ++number) {
        const Order& order = orders[number - 1];
        result.push_back(order.open ? received(number) : order.filled);
    }
    return result;
}
