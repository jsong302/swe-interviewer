// stage: 1
// Skips whole rounds that complete nobody, but walks the open orders for the rest of each trade.
#include <algorithm>
#include <cstddef>
#include <limits>
#include <string>
#include <vector>

std::vector<long long> fills(const std::vector<std::string>& kinds, const std::vector<long long>& values) {
    std::vector<long long> left, filled;
    std::size_t next = 0;  // where to look for the next open order
    long long open = 0;
    for (std::size_t e = 0; e < kinds.size(); ++e) {
        long long value = values[e];
        if (kinds[e] == "ORDER") {
            left.push_back(value);
            filled.push_back(0);
            ++open;
        } else if (kinds[e] == "CANCEL") {
            long long& lots = left[static_cast<std::size_t>(value - 1)];
            if (lots > 0) --open;
            lots = 0;
        } else {
            while (value > 0 && open > 0) {
                if (value > open) {
                    long long least = std::numeric_limits<long long>::max();
                    for (const long long lots : left)
                        if (lots > 0) least = std::min(least, lots);
                    const long long rounds = std::min((value - 1) / open, least - 1);
                    for (std::size_t i = 0; rounds > 0 && i < left.size(); ++i) {
                        if (left[i] == 0) continue;
                        left[i] -= rounds;
                        filled[i] += rounds;
                    }
                    value -= rounds * open;
                }
                for (long long turns = std::min(value, open); turns > 0; --turns) {
                    if (next >= left.size()) next = 0;
                    while (left[next] == 0) next = next + 1 < left.size() ? next + 1 : 0;
                    ++filled[next];
                    --value;
                    if (--left[next] == 0) --open;
                    ++next;
                }
            }
        }
    }
    return filled;
}
