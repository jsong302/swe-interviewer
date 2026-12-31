// stage: 2
// Taking one time back removes all equal ones.
#include <optional>
#include <vector>

class ResponseTimes {
public:
    void add(int time) { change(time, 1); }

    void addMany(int time, long long count) { change(time, count); }

    bool remove(int time) {
        if (counts_[time] == 0) return false;
        change(time, -counts_[time]);
        return true;
    }

    std::optional<int> middle() const { return valueAt((total_ + 1) / 2); }

    std::optional<int> valueAt(long long position) const {
        if (position < 1 || position > total_) return std::nullopt;
        int time = 0;
        long long before = 0;  // so many values are smaller than `time`
        for (int step = slots / 2; step > 0; step /= 2) {
            const long long passed = before + sums_[time + step];
            if (passed < position) {
                time += step;
                before = passed;
            }
        }
        return time;
    }

private:
    static constexpr int slots = 1 << 17;  // the first power of two above the longest time, 100,000

    void change(int time, long long by) {
        total_ += by;
        counts_[time] += by;
        for (int slot = time + 1; slot <= slots; slot += slot & -slot) sums_[slot] += by;
    }

    long long total_ = 0;
    std::vector<long long> counts_ = std::vector<long long>(slots);  // how often each time is in the collection
    // A Fenwick tree over the counts: sums_[i] is the sum of the (i & -i) counts that end just before time i.
    std::vector<long long> sums_ = std::vector<long long>(slots + 1);
};
