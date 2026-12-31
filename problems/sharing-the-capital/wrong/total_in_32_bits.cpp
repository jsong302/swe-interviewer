// stage: 1
#include <array>
#include <cstddef>
#include <vector>

std::vector<long long> shareCapital(int capital, const std::vector<std::vector<std::array<int, 2>>>& strategies) {
    constexpr int leftOut = -1;

    // One unit of gain outweighs all the capital, so the best worth is the
    // highest gain first, and the least capital among equal gains.
    const long long unit = capital + 1;

    // best[c]: the highest worth of the strategies seen so far with c units of capital.
    std::vector<long long> best(capital + 1);
    // For each strategy, the option to take at each amount of capital.
    std::vector<std::vector<int>> choice(strategies.size(), std::vector<int>(capital + 1, leftOut));
    for (std::size_t i = strategies.size(); i-- > 0;) {
        const std::vector<long long> later = best;
        for (std::size_t option = 0; option < strategies[i].size(); ++option) {
            const auto [size, gain] = strategies[i][option];
            const int worth = gain * static_cast<int>(unit) - size;
            for (int left = size; left <= capital; ++left) {
                const long long candidate = later[left - size] + worth;
                if (candidate > best[left]) {
                    best[left] = candidate;
                    choice[i][left] = static_cast<int>(option);
                }
            }
        }
    }

    std::vector<long long> answer{0};
    int left = capital;
    for (std::size_t i = 0; i < strategies.size(); ++i) {
        const int option = choice[i][left];
        answer.push_back(option);
        if (option != leftOut) {
            const auto [size, gain] = strategies[i][option];
            answer[0] += gain;
            left -= size;
        }
    }
    return answer;
}
