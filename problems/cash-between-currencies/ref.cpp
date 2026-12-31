#include <algorithm>
#include <array>
#include <utility>
#include <vector>

std::array<long long, 2> convert(int currencies, const std::vector<std::array<long long, 4>>& offers, int start,
                                 long long amount, int target, int most) {
    constexpr long long unit = 1'000'000;  // rates are quoted for this much of the currency sold
    std::vector<long long> held(currencies);  // the most of each currency that the conversions so far can give
    held[start] = amount;
    int conversions = 0;
    for (int count = 1; count <= most; ++count) {
        std::vector<long long> after = held;
        for (const auto& [sold, bought, rate, least] : offers) {
            if (held[sold] >= least) after[bought] = std::max(after[bought], held[sold] * rate / unit);
        }
        if (after == held) break;  // further conversions cannot help either
        if (after[target] > held[target]) conversions = count;
        held = std::move(after);
    }
    return {held[target], conversions};
}
