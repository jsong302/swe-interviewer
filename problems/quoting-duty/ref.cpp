#include <array>
#include <map>
#include <optional>
#include <vector>

int credit(const std::vector<std::array<int, 3>>& bids, const std::vector<std::array<int, 3>>& asks,
           const std::vector<std::array<int, 2>>& halts, int depth, int shortest) {
    struct Change {
        int bid = 0, ask = 0, halts = 0;
    };
    std::map<int, Change> changes;  // by time
    for (const auto& [start, end, size] : bids) {
        changes[start].bid += size;
        changes[end].bid -= size;
    }
    for (const auto& [start, end, size] : asks) {
        changes[start].ask += size;
        changes[end].ask -= size;
    }
    for (const auto& [start, end] : halts) {
        ++changes[start].halts;
        --changes[end].halts;
    }

    Change live;
    std::optional<int> began;  // when the current stretch began
    int total = 0;
    for (const auto& [time, change] : changes) {
        live.bid += change.bid;
        live.ask += change.ask;
        live.halts += change.halts;
        const bool quoting = live.bid >= depth && live.ask >= depth && live.halts == 0;
        if (quoting && !began) {
            began = time;
        } else if (!quoting && began) {
            if (const int length = time - *began; length >= shortest) total += length;
            began.reset();
        }
    }
    return total;
}
