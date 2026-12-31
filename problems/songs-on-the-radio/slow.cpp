// stage: 1
// Grows a stretch from every start until it has too many different songs. Songs are numbered afresh, so no hashing is needed inside.
#include <cstddef>
#include <unordered_map>
#include <vector>

long long stretches(const std::vector<int>& songs, int k) {
    std::unordered_map<int, int> numbers;
    std::vector<int> song;
    for (const int s : songs) song.push_back(numbers.try_emplace(s, static_cast<int>(numbers.size())).first->second);

    std::vector<std::size_t> seenFrom(numbers.size(), song.size());  // the last start for which the song was seen
    long long total = 0;
    for (std::size_t start = 0; start < song.size(); ++start) {
        int different = 0;
        for (std::size_t i = start; i < song.size(); ++i) {
            if (seenFrom[song[i]] != start) {
                seenFrom[song[i]] = start;
                if (++different > k) break;
            }
            if (different == k) ++total;
        }
    }
    return total;
}
