// stage: 3
#include <algorithm>
#include <array>
#include <iterator>
#include <map>
#include <set>
#include <unordered_map>

class CellStore {
public:
    explicit CellStore(int cells) { openGap(0, cells); }

    int take(int size) {
        const int start = leftmost(size);
        if (start == -1) return -1;
        const int length = closeGap(start);
        blocks_[start] = size;
        openGap(start + size, length - size);
        return start;
    }

    int giveBack(int start) {
        const auto block = blocks_.find(start);
        if (block == blocks_.end()) return 0;
        const int size = block->second;
        blocks_.erase(block);

        int first = start, end = start + size;
        const auto next = gaps_.lower_bound(start);
        if (next != gaps_.begin()) {
            const auto [before, length] = *std::prev(next);
            if (before + length == start) {
                first = before;
                closeGap(first);
            }
        }
        end += closeGap(end);
        openGap(first, end - first);
        return size;
    }

    int resize(int start, int size) {
        const auto block = blocks_.find(start);
        if (block == blocks_.end()) return -1;
        const int end = start + block->second;
        const auto behind = gaps_.find(end);
        const int room = block->second + (behind == gaps_.end() ? 0 : behind->second);
        if (size <= block->second) {
            const int freed = block->second - size;
            block->second = size;
            openGap(start + size, freed);
            return start;
        }
        if (size <= room) {
            closeGap(end);
            block->second = size;
            openGap(start + size, room - size);
            return start;
        }
        const int moved = take(size);
        if (moved != -1) giveBack(start);
        return moved;
    }

private:
    static constexpr int kLargest = 64;  // no block has more cells than this

    int leftmost(int size) const {
        int best = -1;
        for (int length = size; length <= kLargest; ++length) {
            const auto& starts = starts_[length];
            if (!starts.empty() && (best == -1 || *starts.begin() < best)) best = *starts.begin();
        }
        return best;
    }

    void openGap(int start, int length) {
        if (length == 0) return;
        gaps_[start] = length;
        starts_[std::min(length, kLargest)].insert(start);
    }

    /** Forgets the gap that begins here and returns its length, or 0 if there is none. */
    int closeGap(int start) {
        const auto gap = gaps_.find(start);
        if (gap == gaps_.end()) return 0;
        const int length = gap->second;
        gaps_.erase(gap);
        starts_[std::min(length, kLargest)].erase(start);
        return length;
    }

    std::unordered_map<int, int> blocks_;  // start -> length of each block in use
    std::map<int, int> gaps_;              // start -> length of each longest stretch of free cells
    std::array<std::set<int>, kLargest + 1> starts_;  // starts of gaps by length; the last also holds longer gaps
};
