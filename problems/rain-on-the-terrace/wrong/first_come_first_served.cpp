// stage: 1
// Walks inwards in the order of distance, not of water level, so a tile may be settled from the wrong side.
#include <algorithm>
#include <array>
#include <queue>
#include <vector>

long long heldWater(const std::vector<std::vector<int>>& heights, const std::vector<std::array<int, 2>>& drains) {
    const int rows = static_cast<int>(heights.size()), cols = static_cast<int>(heights[0].size());
    std::vector<std::vector<bool>> settled(rows, std::vector<bool>(cols));
    std::queue<std::array<int, 3>> border;
    for (const auto& [r, c] : drains) settled[r][c] = true;
    for (int r = 0; r < rows; ++r) {
        for (int c = 0; c < cols; ++c) {
            if (r == 0 || r == rows - 1 || c == 0 || c == cols - 1) settled[r][c] = true;
            if (settled[r][c]) border.push({heights[r][c], r, c});
        }
    }
    long long water = 0;
    while (!border.empty()) {
        const auto [level, row, col] = border.front();
        border.pop();
        for (const auto& [dr, dc] : std::array<std::array<int, 2>, 4>{{{-1, 0}, {1, 0}, {0, -1}, {0, 1}}}) {
            const int r = row + dr, c = col + dc;
            if (r < 0 || r == rows || c < 0 || c == cols || settled[r][c]) continue;
            settled[r][c] = true;
            const int next = std::max(level, heights[r][c]);
            water += next - heights[r][c];
            border.push({next, r, c});
        }
    }
    return water;
}
