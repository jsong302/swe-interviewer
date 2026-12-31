// stage: 1
// Adds a new island for a cell that is already land.
#include <array>
#include <cstddef>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {

class Islands {
public:
    int add() {
        const int cell = static_cast<int>(parent_.size());
        parent_.push_back(cell);
        size_.push_back(1);
        ++count_;
        return cell;
    }

    void join(int a, int b) {
        int small = find(a), large = find(b);
        if (small == large) return;
        if (size_[small] > size_[large]) std::swap(small, large);
        parent_[small] = large;
        size_[large] += size_[small];
        --count_;
    }

    int count() const { return count_; }

private:
    int find(int cell) {
        while (parent_[cell] != cell) {
            parent_[cell] = parent_[parent_[cell]];  // shorten the way for the next search
            cell = parent_[cell];
        }
        return cell;
    }

    std::vector<int> parent_;  // another cell of the same island, or itself for the cell that stands for the island
    std::vector<int> size_;    // number of cells, kept for the cell that stands for the island
    int count_ = 0;
};

}  // namespace

std::vector<int> countIslands(int rows, int cols, const std::vector<std::array<int, 2>>& cells) {
    const auto position = [cols](int row, int col) { return static_cast<long long>(row) * cols + col; };

    std::unordered_map<long long, int> land;  // position on the map -> number of the cell in `islands`
    land.reserve(cells.size());
    Islands islands;
    std::vector<int> counts;
    counts.reserve(cells.size());
    for (const auto& [row, col] : cells) {
        const auto [entry, _] = land.try_emplace(position(row, col), 0);
        {
            const int cell = entry->second = islands.add();  // also when the cell came up before
            // Rows -1 and `rows` hold no land, so they need no check.
            for (const long long neighbour : {position(row - 1, col), position(row + 1, col), position(row, (col + cols - 1) % cols),
                                              position(row, (col + 1) % cols)}) {
                if (const auto other = land.find(neighbour); other != land.end()) islands.join(cell, other->second);
            }
        }
        counts.push_back(islands.count());
    }
    return counts;
}
