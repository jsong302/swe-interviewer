// stage: 1
// Lowers the level of every tile to what its neighbours allow, again and again, until nothing changes.
#include <algorithm>
#include <array>
#include <vector>

long long heldWater(const std::vector<std::vector<int>>& heights, const std::vector<std::array<int, 2>>& drains) {
    const int rows = static_cast<int>(heights.size()), cols = static_cast<int>(heights[0].size());
    std::vector<std::vector<int>> level = heights;
    for (int r = 1; r < rows - 1; ++r)
        for (int c = 1; c < cols - 1; ++c) level[r][c] = 1'000'000'000;
    for (const auto& [r, c] : drains) level[r][c] = heights[r][c];

    bool changed = true;
    while (changed) {
        changed = false;
        for (int r = 1; r < rows - 1; ++r) {
            for (int c = 1; c < cols - 1; ++c) {
                const int lowest = std::min({level[r - 1][c], level[r + 1][c], level[r][c - 1], level[r][c + 1]});
                const int next = std::max(heights[r][c], lowest);
                if (next < level[r][c]) {
                    level[r][c] = next;
                    changed = true;
                }
            }
        }
    }

    long long water = 0;
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c) water += level[r][c] - heights[r][c];
    return water;
}
