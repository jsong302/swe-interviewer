// stage: 1
#include <vector>

namespace {

struct Run {
    int total;
    int first, last;

    int days() const { return last - first + 1; }

    /** The same run made one day longer, with that day counted for `result`. */
    Run extended(int result) const { return {total + result, first, last + 1}; }
};

/** The better of two runs. If they are equal, the one given first. */
Run better(const Run& a, const Run& b) {
    const bool second = b.total > a.total || (b.total == a.total && b.days() < a.days());
    return second ? b : a;
}

}  // namespace

std::vector<long long> bestRun(const std::vector<int>& results) {
    if (results.empty()) return {};
    Run full{results[0], 0, 0};  // the best run that ends today and counts every day
    Run reduced = full;          // the same, with at most one day left out
    Run best = full;
    for (int day = 1; day < static_cast<int>(results.size()); ++day) {
        const int result = results[day];
        const Run withoutToday = full.extended(0);
        full = better(full.extended(result), {result, day, day});
        reduced = better(better(reduced.extended(result), withoutToday), full);
        best = better(best, reduced);
    }
    return {best.total, best.first, best.last};
}
