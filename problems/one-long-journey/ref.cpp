#include <algorithm>
#include <array>
#include <functional>
#include <map>
#include <string>
#include <utility>
#include <vector>

std::vector<std::string> journey(const std::vector<std::array<std::string, 2>>& tickets) {
    struct Place {
        std::vector<std::string> onward;  // where its unused tickets lead, the first in the alphabet at the end
        int surplus = 0;                  // tickets from it minus tickets to it
    };
    if (tickets.empty()) return {};
    std::map<std::string, Place> places;
    for (const auto& [from, to] : tickets) {
        Place& start = places[from];
        start.onward.push_back(to);
        ++start.surplus;
        --places[to].surplus;
    }

    // With no surplus anywhere, every place has a ticket away from it, so the first in the alphabet will do.
    std::string start = places.begin()->first;
    int starts = 0;
    for (auto& [name, place] : places) {
        std::sort(place.onward.begin(), place.onward.end(), std::greater<>());
        if (place.surplus > 0) {
            starts += place.surplus;
            start = name;
        }
    }
    if (starts > 1) return {};

    std::vector<std::string> path{start};
    std::vector<std::string> finished;  // the journey from its end: places that nothing more leads away from
    while (!path.empty()) {
        auto& onward = places[path.back()].onward;
        if (onward.empty()) {
            finished.push_back(std::move(path.back()));
            path.pop_back();
        } else {
            path.push_back(std::move(onward.back()));
            onward.pop_back();
        }
    }
    if (finished.size() != tickets.size() + 1) return {};
    std::reverse(finished.begin(), finished.end());
    return finished;
}
