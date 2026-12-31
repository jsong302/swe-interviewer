#include "ranking.h"

#include <algorithm>

std::vector<Venue*> bestFirst(const Order& order, std::deque<Venue>& venues) {
    const Side side = order.side;
    std::vector<Venue*> usable;
    for (Venue& venue : venues) {
        const Quote* quote = venue.quote(side);
        if (quote != nullptr && accepts(side, quote->price, order.limit)) {
            usable.push_back(&venue);
        }
    }
    std::ranges::stable_sort(usable, [side](const Venue* a, const Venue* b) {
        const long long moneyA = afterFee(side, a->quote(side)->price, a->fees.current());
        const long long moneyB = afterFee(side, b->quote(side)->price, b->fees.current());
        return side == Side::Buy ? moneyA < moneyB : moneyA > moneyB;
    });
    return usable;
}
