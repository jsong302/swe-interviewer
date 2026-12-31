// stage: 1
// Leaves out the late quotes, but then looks from the end of the day for every trade.
#include <algorithm>
#include <array>
#include <iterator>
#include <unordered_map>
#include <vector>

std::vector<int> prices(const std::vector<std::array<int, 4>>& quotes, const std::vector<std::array<int, 2>>& trades, int oldest) {
    struct Quote {
        int made, arrived, price;
    };
    // For each symbol, only the quotes that were the last one at the moment they arrived.
    std::unordered_map<int, std::vector<Quote>> lastQuotes;
    for (const auto& [symbol, made, arrived, price] : quotes) {
        std::vector<Quote>& known = lastQuotes[symbol];
        if (known.empty() || made >= known.back().made) known.push_back({made, arrived, price});
    }

    std::vector<int> answers;
    answers.reserve(trades.size());
    for (const auto& [symbol, time] : trades) {
        int answer = -1;
        if (const auto found = lastQuotes.find(symbol); found != lastQuotes.end()) {
            const std::vector<Quote>& known = found->second;
            auto later = known.end();
            while (later != known.begin() && std::prev(later)->arrived > time) --later;
            if (later != known.begin()) {
                const Quote& last = *std::prev(later);
                if (time - last.made <= oldest) answer = last.price;
            }
        }
        answers.push_back(answer);
    }
    return answers;
}
