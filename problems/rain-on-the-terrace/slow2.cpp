// stage: 1
// Lowers the levels in passes, each time from another corner, until nothing changes.
#include <algorithm>
#include <array>
#include <vector>

long long heldWater(const std::vector<std::vector<int>>& heights, const std::vector<std::array<int, 2>>& drains) {
    const int rows = static_cast<int>(heights.size()), cols = static_cast<int>(heights[0].size());
    std::vector<std::vector<int>> level = heights;
    for (int r = 1; r < rows - 1; ++r)
        for (int c = 1; c < cols - 1; ++c) level[r][c] = 1'000'000'000;
    for (const auto& [r, c] : drains) level[r][c] = heights[r][c];

    for (int pass = 0, unchanged = 0; unchanged < 4; ++pass) {
        const bool down = pass % 2 == 0, right = pass % 4 < 2;
        bool changed = false;
        for (int i = 1; i < rows - 1; ++i) {
            const int r = down ? i : rows - 1 - i;
            for (int j = 1; j < cols - 1; ++j) {
                const int c = right ? j : cols - 1 - j;
                const int next = std::max(heights[r][c], std::min({level[r - 1][c], level[r + 1][c], level[r][c - 1], level[r][c + 1]}));
                if (next < level[r][c]) {
                    level[r][c] = next;
                    changed = true;
                }
            }
        }
        unchanged = changed ? 0 : unchanged + 1;
    }

    long long water = 0;
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c) water += level[r][c] - heights[r][c];
    return water;
}
