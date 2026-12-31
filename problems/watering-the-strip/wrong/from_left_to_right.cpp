// stage: 1
// Goes by where the sprinklers stand, and stops at the first one that cannot reach back far enough.
#include <algorithm>
#include <array>
#include <cstddef>
#include <vector>

int fewest(int length, const std::vector<std::array<int, 2>>& sprinklers) {
    auto sorted = sprinklers;
    std::sort(sorted.begin(), sorted.end());
    long long wet = 0, farthest = 0;
    int used = 0;
    std::size_t i = 0;
    while (wet < length) {
        while (i < sorted.size() && static_cast<long long>(sorted[i][0]) - sorted[i][1] <= wet) {
            farthest = std::max(farthest, static_cast<long long>(sorted[i][0]) + sorted[i][1]);
            ++i;
        }
        if (farthest == wet) return -1;
        wet = farthest;
        ++used;
    }
    return used;
}
