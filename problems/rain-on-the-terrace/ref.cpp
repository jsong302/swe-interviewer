#include <algorithm>
#include <array>
#include <functional>
#include <queue>
#include <tuple>
#include <utility>
#include <vector>

long long heldWater(const std::vector<std::vector<int>>& heights, const std::vector<std::array<int, 2>>& drains) {
    const int rows = static_cast<int>(heights.size()), cols = static_cast<int>(heights[0].size());
    std::vector<std::vector<bool>> settled(rows, std::vector<bool>(cols));

    // Settled tiles whose neighbours are still to be looked at, lowest water level first.
    using Tile = std::tuple<int, int, int>;  // water level, row, column
    std::priority_queue<Tile, std::vector<Tile>, std::greater<>> border;

    // Water leaves over the outer edge and through the drains, so the level there is the height of the tile.
    for (const auto& [r, c] : drains) settled[r][c] = true;
    for (int r = 0; r < rows; ++r) {
        for (int c = 0; c < cols; ++c) {
            if (r == 0 || r == rows - 1 || c == 0 || c == cols - 1) settled[r][c] = true;
            if (settled[r][c]) border.emplace(heights[r][c], r, c);
        }
    }

    long long water = 0;
    while (!border.empty()) {
        const auto [level, row, col] = border.top();
        border.pop();
        for (const auto& [r, c] : {std::pair(row - 1, col), std::pair(row + 1, col), std::pair(row, col - 1), std::pair(row, col + 1)}) {
            if (r < 0 || r == rows || c < 0 || c == cols || settled[r][c]) continue;
            settled[r][c] = true;
            const int nextLevel = std::max(level, heights[r][c]);
            water += nextLevel - heights[r][c];
            border.emplace(nextLevel, r, c);
        }
    }
    return water;
}
