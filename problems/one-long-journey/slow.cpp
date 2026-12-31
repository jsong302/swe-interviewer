// stage: 1
// Before each ride, checks that all the tickets left can still be used from the place it leads to.
#include <array>
#include <map>
#include <set>
#include <string>
#include <vector>

namespace {

using Tickets = std::map<std::string, std::multiset<std::string>>;

bool allInReach(const Tickets& onward, const std::string& from) {
    std::set<std::string> seen{from};
    std::vector<std::string> waiting{from};
    while (!waiting.empty()) {
        const auto found = onward.find(waiting.back());
        waiting.pop_back();
        if (found == onward.end()) continue;
        for (const auto& end : found->second)
            if (seen.insert(end).second) waiting.push_back(end);
    }
    for (const auto& [place, ends] : onward)
        if (!ends.empty() && !seen.count(place)) return false;
    return true;
}

}  // namespace

std::vector<std::string> journey(const std::vector<std::array<std::string, 2>>& tickets) {
    if (tickets.empty()) return {};
    Tickets onward;
    std::map<std::string, int> surplus;
    for (const auto& [from, to] : tickets) {
        onward[from].insert(to);
        ++surplus[from];
        --surplus[to];
    }
    std::string here = onward.begin()->first;
    int starts = 0;
    for (const auto& [place, extra] : surplus)
        if (extra > 0) {
            starts += extra;
            here = place;
        }
    if (starts > 1 || !allInReach(onward, here)) return {};
    std::vector<std::string> route{here};
    while (route.size() <= tickets.size()) {
        auto& ends = onward[here];
        const std::set<std::string> choices(ends.begin(), ends.end());
        for (const auto& end : choices) {
            ends.erase(ends.find(end));
            if (allInReach(onward, end)) {
                here = end;
                break;
            }
            ends.insert(end);
        }
        route.push_back(here);
    }
    return route;
}
