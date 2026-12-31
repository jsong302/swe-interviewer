#include "exposure.h"

#include <algorithm>
#include <cstdlib>
#include <utility>

long long Exposure::with_more(const std::string& client, const std::string& symbol, Side side, long long shares) const {
    SharesBySymbol extra{{symbol, shares}};
    return side == Side::buy ? total(client, std::move(extra), {}) : total(client, {}, std::move(extra));
}

long long Exposure::total(const std::string& client, SharesBySymbol buying, SharesBySymbol selling) const {
    for (const Order* order : orders_.working(client)) {
        (order->side == Side::buy ? buying : selling)[order->symbol] += order->open();
    }
    // Give every symbol an entry in `held`, so that one loop sees them all.
    SharesBySymbol held = positions_.of(client);
    for (const auto& [symbol, shares] : buying) held.try_emplace(symbol, 0);
    for (const auto& [symbol, shares] : selling) held.try_emplace(symbol, 0);

    long long total = 0;
    for (const auto& [symbol, shares] : held) {
        const long long if_all_bought = std::llabs(shares + buying[symbol]);
        const long long if_all_sold = std::llabs(shares - selling[symbol]);
        total += std::max(if_all_bought, if_all_sold) * prices_.latest(symbol);
    }
    return total;
}
