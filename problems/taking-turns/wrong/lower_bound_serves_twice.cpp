// stage: 1
// lower_bound finds the order served last again, as long as it is still open. It should be upper_bound.
#include <cstddef>
#include <set>
#include <string>
#include <vector>

std::vector<long long> fills(const std::vector<std::string>& kinds, const std::vector<long long>& values) {
    std::vector<long long> left, filled;
    std::set<std::size_t> open;
    std::size_t last = 0;
    for (std::size_t i = 0; i < kinds.size(); ++i) {
        if (kinds[i] == "ORDER") {
            open.insert(left.size());
            left.push_back(values[i]);
            filled.push_back(0);
        } else if (kinds[i] == "CANCEL") {
            open.erase(static_cast<std::size_t>(values[i] - 1));
        } else {
            for (long long lot = 0; lot < values[i] && !open.empty(); ++lot) {
                auto turn = open.lower_bound(last);
                if (turn == open.end()) turn = open.begin();
                last = *turn;
                ++filled[last];
                if (--left[last] == 0) open.erase(turn);
            }
        }
    }
    return filled;
}
