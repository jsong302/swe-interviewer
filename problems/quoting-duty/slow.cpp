// stage: 1
// Adds up every order again at each time when anything changes.
#include <algorithm>
#include <array>
#include <set>
#include <vector>

namespace {

int liveSize(const std::vector<std::array<int, 3>>& orders, int time) {
    int total = 0;
    for (const auto& [start, end, size] : orders)
        if (start <= time && time < end) total += size;
    return total;
}

}  // namespace

int credit(const std::vector<std::array<int, 3>>& bids, const std::vector<std::array<int, 3>>& asks,
           const std::vector<std::array<int, 2>>& halts, int depth, int shortest) {
    std::set<int> times;
    for (const auto& row : bids) times.insert({row[0], row[1]});
    for (const auto& row : asks) times.insert({row[0], row[1]});
    for (const auto& row : halts) times.insert({row[0], row[1]});

    int total = 0, began = -1;
    for (const int time : times) {
        const bool halted = std::any_of(halts.begin(), halts.end(), [time](const auto& h) { return h[0] <= time && time < h[1]; });
        const bool quoting = liveSize(bids, time) >= depth && liveSize(asks, time) >= depth && !halted;
        if (quoting && began < 0) {
            began = time;
        } else if (!quoting && began >= 0) {
            if (time - began >= shortest) total += time - began;
            began = -1;
        }
    }
    return total;
}
