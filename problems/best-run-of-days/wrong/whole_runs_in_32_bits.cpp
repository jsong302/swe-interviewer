// stage: 1
// Keeps the totals of runs that leave a day out in 64 bits, but those of whole runs in 32 bits.
#include <vector>

namespace {

struct Run {
    long long total;
    int first, last;
};

bool isBetter(const Run& a, const Run& b) {
    return a.total > b.total || (a.total == b.total && a.last - a.first < b.last - b.first);
}

}  // namespace

std::vector<long long> bestRun(const std::vector<int>& results) {
    const int days = static_cast<int>(results.size());
    if (days == 0) return {};
    Run best{results[0], 0, 0}, reduced{};
    int total = results[0], first = 0;  // of the run that counts every day
    for (int day = 1; day < days; ++day) {
        const Run withoutToday{total, first, day};
        if (day > 1) reduced = {reduced.total + results[day], reduced.first, day};
        if (day == 1 || isBetter(withoutToday, reduced)) reduced = withoutToday;
        if (total > 0) {
            total = static_cast<int>(static_cast<unsigned>(total) + static_cast<unsigned>(results[day]));
        } else {
            total = results[day];
            first = day;
        }
        if (isBetter({total, first, day}, best)) best = {total, first, day};
        if (isBetter(reduced, best)) best = reduced;
    }
    return {best.total, best.first, best.last};
}
