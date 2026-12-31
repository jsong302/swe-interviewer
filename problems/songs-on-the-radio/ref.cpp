#include <cstddef>
#include <unordered_map>
#include <vector>

namespace {

// How many stretches have at most `most` different songs.
long long withAtMost(const std::vector<int>& songs, int most) {
    std::unordered_map<int, int> plays;  // song -> times it was played from `first` to `last`
    long long total = 0;
    int different = 0;
    std::size_t first = 0;
    for (std::size_t last = 0; last < songs.size(); ++last) {
        if (plays[songs[last]]++ == 0) ++different;
        while (different > most) {
            if (--plays[songs[first]] == 0) --different;
            ++first;
        }
        total += static_cast<long long>(last + 1 - first);  // one for each start from `first` to `last`
    }
    return total;
}

}  // namespace

long long stretches(const std::vector<int>& songs, int k) {
    return withAtMost(songs, k) - withAtMost(songs, k - 1);
}
