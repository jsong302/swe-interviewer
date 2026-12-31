#include "symbols.h"

#include "resolver.h"

const Item* Symbols::find(const std::string& symbol, long long time) const {
    const Item* best = nullptr;
    long long bestSince = 0;
    for (const Item* item : items_) {
        const History* history = item->findHistory(kSymbol);
        const Fact* fact = history == nullptr ? nullptr : history->at(time);
        if (fact == nullptr || fact->value != symbol || !item->lifetime.covers(time)) {
            continue;
        }
        const bool isEarlierItem = best != nullptr && fact->time == bestSince && item->order < best->order;
        if (best == nullptr || fact->time > bestSince || isEarlierItem) {
            best = item;
            bestSince = fact->time;
        }
    }
    return best;
}
