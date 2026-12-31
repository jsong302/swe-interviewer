// stage: 1
// Counts a space after the last word, so a word that fits exactly goes to the next line.
#include <cstddef>
#include <string>
#include <vector>

std::string layout(const std::vector<std::string>& words, int width) {
    const std::size_t lineWidth = width;
    std::string text;
    bool wideOnLeft = true;

    // Appends the words from first up to but not including end, with this many spaces shared between the gaps.
    const auto appendSpread = [&](std::size_t first, std::size_t end, std::size_t spaces) {
        text += words[first];
        const std::size_t gaps = end - first - 1;
        if (gaps == 0) return;
        const std::size_t narrow = spaces / gaps, extra = spaces % gaps;
        for (std::size_t gap = 0; gap < gaps; ++gap) {
            const bool wide = wideOnLeft ? gap < extra : gap >= gaps - extra;
            text.append(wide ? narrow + 1 : narrow, ' ');
            text += words[first + 1 + gap];
        }
    };

    std::size_t first = 0;    // the first word of the current line
    std::size_t letters = 0;  // the length of the words in the line, without spaces
    for (std::size_t i = 0; i < words.size(); ++i) {
        const std::size_t gaps = i - first;
        if (i > first && letters + gaps + words[i].size() + 1 > lineWidth) {
            appendSpread(first, i, lineWidth - letters);
            text += '\n';
            first = i;
            letters = 0;
            wideOnLeft = !wideOnLeft;
        }
        letters += words[i].size();
    }
    if (!words.empty()) appendSpread(first, words.size(), words.size() - first - 1);  // one space in each gap
    return text;
}
