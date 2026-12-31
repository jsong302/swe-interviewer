// stage: 1
// Before it takes an offer, it walks the links it has so far to see whether the two ends are joined.
#include <algorithm>
#include <array>
#include <vector>

namespace {

using Neighbours = std::vector<std::vector<int>>;

bool joined(const Neighbours& next, int from, int to) {
    std::vector<bool> seen(next.size());
    std::vector<int> todo{from};
    seen[from] = true;
    while (!todo.empty()) {
        const int site = todo.back();
        todo.pop_back();
        if (site == to) return true;
        for (const int other : next[site]) {
            if (!seen[other]) {
                seen[other] = true;
                todo.push_back(other);
            }
        }
    }
    return false;
}

std::vector<long long> cheapest(int sites, const std::vector<std::array<int, 2>>& existing, std::vector<std::array<int, 4>> links) {
    Neighbours next(sites);
    for (const auto& [a, b] : existing) {
        next[a].push_back(b);
        next[b].push_back(a);
    }
    std::sort(links.begin(), links.end());
    std::vector<long long> answer{0};
    for (const auto& [price, number, a, b] : links) {
        if (joined(next, a, b)) continue;
        next[a].push_back(b);
        next[b].push_back(a);
        answer[0] += price;
        answer.push_back(number);
    }
    for (int site = 1; site < sites; ++site)
        if (!joined(next, site, 0)) return {};
    std::sort(answer.begin() + 1, answer.end());
    return answer;
}

}  // namespace

std::vector<long long> joinSites(int sites, const std::vector<std::array<int, 2>>& existing,
                                 const std::vector<std::array<int, 3>>& offers, const std::vector<int>& ports) {
    std::vector<std::array<int, 4>> links;
    for (int i = 0; i < static_cast<int>(offers.size()); ++i) links.push_back({offers[i][2], i, offers[i][0], offers[i][1]});
    const auto direct = cheapest(sites, existing, links);
    for (int s = 0; s < sites; ++s)
        if (ports[s] > 0) links.push_back({ports[s], static_cast<int>(offers.size()) + s, s, sites});
    const auto carrier = cheapest(sites + 1, existing, links);
    if (direct.empty()) return carrier;
    return carrier.empty() || direct[0] <= carrier[0] ? direct : carrier;
}
