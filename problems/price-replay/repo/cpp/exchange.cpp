#include "exchange.h"

#include <algorithm>
#include <optional>

std::vector<Trade> Exchange::match(Book& book, const Bar& bar) const {
    std::vector<Trade> trades;
    for (const Side side : kSides) {
        long long available = bar.volume * share_ / 100;
        for (Order* order : book.openOrders(side, bar)) {
            const std::optional<long long> price = order->priceIn(bar);
            if (!price || available == 0) {
                break;
            }
            const long long quantity = std::min(order->left(), available);
            order->traded += quantity;
            available -= quantity;
            trades.push_back({order, quantity, *price});
        }
    }
    return trades;
}
