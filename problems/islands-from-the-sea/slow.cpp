// stage: 1
// Counts the islands again from the beginning after every step.
#include <array>
#include <set>
#include <utility>
#include <vector>

std::vector<int> countIslands(int rows, int cols, const std::vector<std::array<int, 2>>& cells) {
    using Cell = std::pair<int, int>;
    std::set<Cell> land;
    std::vector<int> counts;
    for (const auto& [row, col] : cells) {
        land.insert({row, col});
        std::set<Cell> seen;
        int count = 0;
        for (const Cell& start : land) {
            if (!seen.insert(start).second) continue;
            ++count;
            std::vector<Cell> todo{start};
            while (!todo.empty()) {
                const auto [r, c] = todo.back();
                todo.pop_back();
                for (const Cell& next : {Cell{r - 1, c}, Cell{r + 1, c}, Cell{r, (c + cols - 1) % cols}, Cell{r, (c + 1) % cols}})
                    if (land.count(next) && seen.insert(next).second) todo.push_back(next);
            }
        }
        counts.push_back(count);
    }
    return counts;
}
