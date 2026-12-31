// stage: 2
// Keeps a count for every possible time, and adds the counts up from the start at every question.
#include <optional>
#include <vector>

class ResponseTimes {
public:
    void add(int time) { addMany(time, 1); }

    void addMany(int time, long long count) {
        counts_[time] += count;
        total_ += count;
    }

    bool remove(int time) {
        if (counts_[time] == 0) return false;
        --counts_[time];
        --total_;
        return true;
    }

    std::optional<int> middle() const {
        if (total_ == 0) return std::nullopt;
        long long position = (total_ + 1) / 2;
        int time = 0;
        while (position > counts_[time]) position -= counts_[time++];
        return time;
    }

private:
    std::vector<long long> counts_ = std::vector<long long>(100'001);
    long long total_ = 0;
};
