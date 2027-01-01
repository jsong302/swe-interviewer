#include "exchange.h"

#include <algorithm>
#include <optional>

std::vector<Trade> Exchange::match(Book& book, const Bar& bar) const {
    std::vector<Trade> trades;
    book.start(bar);
    for (const Side side : kSides) {
        long long available = bar.volume * share_ / 100;
        while (available > 0) {
            Order* order = book.first(side, bar);
            const std::optional<long long> price = order == nullptr ? std::nullopt : order->priceIn(bar);
            if (!price) {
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
