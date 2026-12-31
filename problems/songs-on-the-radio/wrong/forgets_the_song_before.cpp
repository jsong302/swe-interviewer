// stage: 1
// Starts afresh at the end of a stretch that was full, so stretches that overlap it are lost.
#include <set>
#include <vector>

long long stretches(const std::vector<int>& songs, int k) {
    std::set<int> seen;
    long long total = 0;
    for (const int song : songs) {
        seen.insert(song);
        if (static_cast<int>(seen.size()) > k) seen = {song};
        if (static_cast<int>(seen.size()) == k) ++total;
    }
    return total;
}
