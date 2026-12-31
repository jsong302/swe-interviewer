#include "exposure.h"

long long Exposure::of(const std::string& client) const {
    // Prices move all the time, so only the share counts are kept up to date, never this sum.
    long long total = 0;
    for (const auto& [symbol, line] : positions_.of(client)) total += line.worst() * prices_.latest(symbol);
    return total;
}

long long Exposure::increase(const std::string& client, const std::string& symbol, Side side, long long shares) const {
    const Line now = positions_.get(client, symbol);
    Line then = now;
    then.open(side, shares);
    return (then.worst() - now.worst()) * prices_.latest(symbol);
}
