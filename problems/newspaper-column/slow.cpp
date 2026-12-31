// stage: 1
// Builds a new text from the old one for each line, which copies the whole text so far.
#include <cstddef>
#include <string>
#include <vector>

std::string layout(const std::vector<std::string>& words, int width) {
    std::string text;
    std::size_t first = 0;
    int lineNumber = 0;
    while (first < words.size()) {
        std::size_t end = first;
        int used = -1;
        while (end < words.size() && used + 1 + static_cast<int>(words[end].size()) <= width) used += 1 + static_cast<int>(words[end++].size());
        ++lineNumber;
        const int gaps = static_cast<int>(end - first) - 1;
        const int spaces = width - used + gaps;  // all the spaces in the line
        std::string line = words[first];
        for (int gap = 0; gap < gaps; ++gap) {
            const int extra = spaces % gaps;
            const bool wide = lineNumber % 2 == 1 ? gap < extra : gap >= gaps - extra;
            const int size = end == words.size() ? 1 : spaces / gaps + wide;
            line = line + std::string(size, ' ') + words[first + 1 + gap];
        }
        text = text + line + (end < words.size() ? "\n" : "");
        first = end;
    }
    return text;
}
