// stage: 1
// Tries each size of a strategy, and shares what is left between the later ones in the same way.
#include <array>
#include <cstddef>
#include <vector>

namespace {

struct Share {
    long long gain = 0;
    int used = 0;
    std::vector<int> taken;  // the last strategy first
};

Share best(const std::vector<std::vector<std::array<int, 2>>>& strategies, std::size_t i, int left) {
    if (i == strategies.size()) return {};
    Share top = best(strategies, i + 1, left);
    top.taken.push_back(-1);
    for (std::size_t k = 0; k < strategies[i].size(); ++k) {
        const auto [size, gain] = strategies[i][k];
        if (size > left) continue;
        Share next = best(strategies, i + 1, left - size);
        next.gain += gain;
        next.used += size;
        next.taken.push_back(static_cast<int>(k));
        if (next.gain > top.gain || (next.gain == top.gain && next.used < top.used)) top = next;
    }
    return top;
}

}  // namespace

std::vector<long long> shareCapital(int capital, const std::vector<std::vector<std::array<int, 2>>>& strategies) {
    const Share share = best(strategies, 0, capital);
    std::vector<long long> answer{share.gain};
    answer.insert(answer.end(), share.taken.rbegin(), share.taken.rend());
    return answer;
}
