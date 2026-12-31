// stage: 1
// Adds each line to the text with +, which copies the whole text so far.
import java.util.*;

class NewspaperColumn {
    static String layout(String[] words, int width) {
        String text = "";
        int first = 0, lineNumber = 0;
        while (first < words.length) {
            int end = first, used = -1;
            while (end < words.length && used + 1 + words[end].length() <= width) used += 1 + words[end++].length();
            lineNumber++;
            int gaps = end - first - 1;
            StringBuilder line = new StringBuilder(words[first]);
            int spaces = width - used + gaps; // all the spaces in the line
            for (int gap = 0; gap < gaps; gap++) {
                int size = spaces / gaps, extra = spaces % gaps;
                if (lineNumber % 2 == 1 ? gap < extra : gap >= gaps - extra) size++;
                if (end == words.length) size = 1;
                line.append(" ".repeat(size)).append(words[first + 1 + gap]);
            }
            text = text + line + (end < words.length ? "\n" : "");
            first = end;
        }
        return text;
    }
}
