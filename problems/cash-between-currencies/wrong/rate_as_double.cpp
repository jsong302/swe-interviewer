// stage: 1
#include <algorithm>
#include <array>
#include <vector>

std::array<long long, 2> convert(int currencies, const std::vector<std::array<long long, 4>>& offers, int start,
                                 long long amount, int target, int most) {
    std::vector<long long> held(currencies);
    held[start] = amount;
    int conversions = 0;
    for (int count = 1; count <= most; ++count) {
        std::vector<long long> after = held;
        for (const auto& [sold, bought, rate, least] : offers) {
            const double price = static_cast<double>(rate) / 1e6;
            if (held[sold] >= least) after[bought] = std::max(after[bought], static_cast<long long>(static_cast<double>(held[sold]) * price));
        }
        if (after[target] > held[target]) conversions = count;
        held = after;
    }
    return {held[target], conversions};
}
