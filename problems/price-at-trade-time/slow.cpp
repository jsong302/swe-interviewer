// stage: 1
// Reads the quotes again for every trade.
#include <array>
#include <vector>

std::vector<int> prices(const std::vector<std::array<int, 4>>& quotes, const std::vector<std::array<int, 2>>& trades, int oldest) {
    std::vector<int> answers;
    for (const auto& [wanted, time] : trades) {
        int newest = time - oldest, answer = -1;
        for (const auto& [symbol, made, arrived, price] : quotes) {
            if (arrived > time) break;
            if (symbol == wanted && made >= newest) {
                newest = made;
                answer = price;
            }
        }
        answers.push_back(answer);
    }
    return answers;
}
