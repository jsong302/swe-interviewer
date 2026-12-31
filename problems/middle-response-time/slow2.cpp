// stage: 2
// Remembers where it found the last answer, and walks from there to the next one.
#include <optional>
#include <vector>

class ResponseTimes {
public:
    void add(int time) { addMany(time, 1); }

    void addMany(int time, long long count) {
        counts_[time] += count;
        total_ += count;
        if (time < at_) below_ += count;
    }

    bool remove(int time) {
        if (counts_[time] == 0) return false;
        addMany(time, -1);
        return true;
    }

    std::optional<int> middle() { return valueAt((total_ + 1) / 2); }

    std::optional<int> valueAt(long long position) {
        if (position < 1 || position > total_) return std::nullopt;
        while (below_ >= position) below_ -= counts_[--at_];
        while (below_ + counts_[at_] < position) below_ += counts_[at_++];
        return at_;
    }

private:
    std::vector<long long> counts_ = std::vector<long long>(100'001);
    long long total_ = 0;
    int at_ = 0;
    long long below_ = 0;  // how many times are shorter than at_
};
