// stage: 1
// Always takes the first place in the alphabet and gives up when it gets stuck.
#include <array>
#include <map>
#include <set>
#include <string>
#include <vector>

std::vector<std::string> journey(const std::vector<std::array<std::string, 2>>& tickets) {
    if (tickets.empty()) return {};
    std::map<std::string, std::multiset<std::string>> onward;
    std::map<std::string, int> surplus;
    for (const auto& [from, to] : tickets) {
        onward[from].insert(to);
        ++surplus[from];
        --surplus[to];
    }
    std::string here = onward.begin()->first;
    for (const auto& [place, extra] : surplus)
        if (extra > 0) here = place;

    std::vector<std::string> route{here};
    while (!onward[here].empty()) {
        const std::string next = *onward[here].begin();
        onward[here].erase(onward[here].begin());
        here = next;
        route.push_back(here);
    }
    if (route.size() != tickets.size() + 1) return {};
    return route;
}
