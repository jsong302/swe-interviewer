// stage: 1
// Decides in the right order, but adds up all links into a node each time it decides.
#include <array>
#include <cstddef>
#include <cstdlib>
#include <set>
#include <utility>
#include <vector>

std::vector<long long> settle(const std::vector<long long>& thresholds, const std::vector<std::array<int, 3>>& links,
                              const std::vector<std::pair<int, long long>>& updates) {
    const std::size_t n = thresholds.size();
    std::vector<std::vector<std::pair<int, int>>> into(n), readers(n);  // the other node, and the weight
    for (const auto& [from, to, weight] : links) {
        into[to].emplace_back(from, weight);
        readers[from].emplace_back(to, weight);
    }

    std::vector<std::size_t> waitingFor(n);
    std::vector<int> order, rank(n);
    for (std::size_t node = 0; node < n; ++node) {
        waitingFor[node] = into[node].size();
        if (waitingFor[node] == 0) order.push_back(static_cast<int>(node));
    }
    for (std::size_t place = 0; place < order.size(); ++place) {
        rank[order[place]] = static_cast<int>(place);
        for (const auto& [reader, weight] : readers[order[place]])
            if (--waitingFor[reader] == 0) order.push_back(reader);
    }

    std::vector<long long> published(n);
    for (const auto& [input, newValue] : updates) {
        std::set<int> toDecide{rank[input]};
        while (!toDecide.empty()) {
            const int node = order[toDecide.extract(toDecide.begin()).value()];
            long long value = into[node].empty() ? newValue : 0;
            for (const auto& [source, weight] : into[node]) value += weight * published[source];
            if (std::abs(value - published[node]) < thresholds[node]) continue;
            published[node] = value;
            for (const auto& [reader, weight] : readers[node]) toDecide.insert(rank[reader]);
        }
    }
    return published;
}
