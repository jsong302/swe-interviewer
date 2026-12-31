// stage: 2
#include <iterator>
#include <map>
#include <unordered_map>

/** Keeps the gaps in order and looks through them from the left. */
class CellStore {
public:
    explicit CellStore(int cells) { gaps_[0] = cells; }

    int take(int size) {
        for (auto gap = gaps_.begin(); gap != gaps_.end(); ++gap) {
            const auto [start, length] = *gap;
            if (length < size) continue;
            gaps_.erase(gap);
            if (length > size) gaps_[start + size] = length - size;
            blocks_[start] = size;
            return start;
        }
        return -1;
    }

    int giveBack(int start) {
        const auto block = blocks_.find(start);
        if (block == blocks_.end()) return 0;
        const int size = block->second;
        blocks_.erase(block);
        int length = size;
        auto next = gaps_.lower_bound(start);
        if (next != gaps_.end() && next->first == start + size) {
            length += next->second;
            next = gaps_.erase(next);
        }
        if (next != gaps_.begin()) {
            const auto before = std::prev(next);
            if (before->first + before->second == start) {
                before->second += length;
                return size;
            }
        }
        gaps_[start] = length;
        return size;
    }

private:
    std::unordered_map<int, int> blocks_;
    std::map<int, int> gaps_;
};
