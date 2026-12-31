// stage: 2
#include <algorithm>
#include <array>
#include <limits>
#include <unordered_map>
#include <unordered_set>

/** Groups the gaps by length, and looks through a whole group for its lowest start. */
class CellStore {
public:
    explicit CellStore(int cells) { open(0, cells); }

    int take(int size) {
        int start = std::numeric_limits<int>::max();
        for (int length = size; length <= kLargest; ++length)
            for (const int gap : groups_[length]) start = std::min(start, gap);
        if (start == std::numeric_limits<int>::max()) return -1;
        const int length = close(start);
        blocks_[start] = size;
        open(start + size, length - size);
        return start;
    }

    int giveBack(int start) {
        const auto block = blocks_.find(start);
        if (block == blocks_.end()) return 0;
        const int size = block->second;
        blocks_.erase(block);
        int first = start, end = start + size;
        if (const auto before = ends_.find(start); before != ends_.end()) {
            first = before->second;
            close(first);
        }
        end += close(end);
        open(first, end - first);
        return size;
    }

private:
    static constexpr int kLargest = 64;

    void open(int start, int length) {
        if (length == 0) return;
        gaps_[start] = length;
        ends_[start + length] = start;
        groups_[std::min(length, kLargest)].insert(start);
    }

    int close(int start) {
        const auto gap = gaps_.find(start);
        if (gap == gaps_.end()) return 0;
        const int length = gap->second;
        gaps_.erase(gap);
        ends_.erase(start + length);
        groups_[std::min(length, kLargest)].erase(start);
        return length;
    }

    std::unordered_map<int, int> blocks_, gaps_, ends_;
    std::array<std::unordered_set<int>, kLargest + 1> groups_;
};
