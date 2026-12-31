// stage: 1
// Sorts the waiting messages again after each row.
#include <algorithm>
#include <array>
#include <cstddef>
#include <map>
#include <tuple>
#include <vector>

std::vector<std::array<int, 3>> merge(int exchanges, const std::vector<std::array<long long, 4>>& arrivals) {
    using Key = std::tuple<long long, int, int>;  // sent, exchange, number
    std::vector<std::array<int, 2>> delivered(exchanges);
    std::vector<std::map<int, long long>> arrived(exchanges);
    std::vector<Key> toCome;
    for (int e = 0; e < exchanges; ++e) toCome.emplace_back(0, e, 1);

    std::vector<Key> waiting;
    std::vector<std::array<int, 3>> stream;
    for (std::size_t step = 0; step < arrivals.size(); ++step) {
        const int exchange = static_cast<int>(arrivals[step][0]), number = static_cast<int>(arrivals[step][2]);
        delivered[exchange][arrivals[step][1]] = number;
        auto& known = arrived[exchange];
        if (known.emplace(number, arrivals[step][3]).second) waiting.emplace_back(arrivals[step][3], exchange, number);
        auto& [latest, self, missing] = toCome[exchange];
        for (;; ++missing) {
            const auto found = known.find(missing);
            if (found != known.end()) latest = found->second;
            else if (missing > std::min(delivered[exchange][0], delivered[exchange][1])) break;
        }

        std::sort(waiting.begin(), waiting.end());
        const Key limit = *std::min_element(toCome.begin(), toCome.end());
        const auto rest = step + 1 == arrivals.size() ? waiting.end() : std::lower_bound(waiting.begin(), waiting.end(), limit);
        for (auto it = waiting.begin(); it != rest; ++it) stream.push_back({std::get<1>(*it), std::get<2>(*it), static_cast<int>(step)});
        waiting.erase(waiting.begin(), rest);
    }
    return stream;
}
