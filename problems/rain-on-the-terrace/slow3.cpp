// stage: 1
// Walks inwards in any order, and goes back to a tile whenever its level turns out to be lower.
#include <algorithm>
#include <array>
#include <queue>
#include <vector>

long long heldWater(const std::vector<std::vector<int>>& heights, const std::vector<std::array<int, 2>>& drains) {
    const int rows = static_cast<int>(heights.size()), cols = static_cast<int>(heights[0].size());
    std::vector<std::vector<int>> level(rows, std::vector<int>(cols, 2'000'000'000));
    std::queue<std::array<int, 2>> waiting;
    const auto lower = [&](int r, int c, int to) {
        if (to >= level[r][c]) return;
        level[r][c] = to;
        waiting.push({r, c});
    };
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c)
            if (r == 0 || r == rows - 1 || c == 0 || c == cols - 1) lower(r, c, heights[r][c]);
    for (const auto& [r, c] : drains) lower(r, c, heights[r][c]);

    while (!waiting.empty()) {
        const auto [row, col] = waiting.front();
        waiting.pop();
        for (const auto& [r, c] : {std::array{row - 1, col}, std::array{row + 1, col}, std::array{row, col - 1}, std::array{row, col + 1}})
            if (r >= 0 && r < rows && c >= 0 && c < cols) lower(r, c, std::max(level[row][col], heights[r][c]));
    }

    long long water = 0;
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c) water += level[r][c] - heights[r][c];
    return water;
}
