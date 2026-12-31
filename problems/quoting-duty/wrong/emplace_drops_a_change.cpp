// stage: 1
// map::emplace does nothing when the key is already there, so a second change at the same time is lost.
#include <array>
#include <map>
#include <optional>
#include <set>
#include <vector>

int credit(const std::vector<std::array<int, 3>>& bids, const std::vector<std::array<int, 3>>& asks,
           const std::vector<std::array<int, 2>>& halts, int depth, int shortest) {
    std::map<int, int> bidChanges, askChanges, haltChanges;
    std::set<int> times;
    const auto addPeriod = [&times](std::map<int, int>& changes, int start, int end, int amount) {
        changes.emplace(start, amount);
        changes.emplace(end, -amount);
        times.insert({start, end});
    };
    for (const auto& [start, end, size] : bids) addPeriod(bidChanges, start, end, size);
    for (const auto& [start, end, size] : asks) addPeriod(askChanges, start, end, size);
    for (const auto& [start, end] : halts) addPeriod(haltChanges, start, end, 1);

    int bid = 0, ask = 0, halted = 0, total = 0;
    std::optional<int> began;
    for (const int time : times) {
        bid += bidChanges[time];
        ask += askChanges[time];
        halted += haltChanges[time];
        const bool quoting = bid >= depth && ask >= depth && halted == 0;
        if (quoting && !began) {
            began = time;
        } else if (!quoting && began) {
            if (time - *began >= shortest) total += time - *began;
            began.reset();
        }
    }
    return total;
}
