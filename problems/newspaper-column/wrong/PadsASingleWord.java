// stage: 1
// Fills a line of one word up with spaces.
import java.util.*;

class NewspaperColumn {
    static String layout(String[] words, int width) {
        StringBuilder text = new StringBuilder();
        int first = 0;   // the first word of the current line
        int letters = 0; // the length of the words in the line, without spaces
        boolean wideOnLeft = true;
        for (int i = 0; i < words.length; i++) {
            int gaps = i - first;
            if (letters + gaps + words[i].length() > width) {
                appendSpread(text, words, first, i, width - letters, wideOnLeft);
                text.append('\n');
                first = i;
                letters = 0;
                wideOnLeft = !wideOnLeft;
            }
            letters += words[i].length();
        }
        return text.append(String.join(" ", Arrays.asList(words).subList(first, words.length))).toString();
    }

    /** Appends words from `first` up to but not including `end`, with this many spaces shared between the gaps. */
    private static void appendSpread(StringBuilder text, String[] words, int first, int end, int spaces, boolean wideOnLeft) {
        text.append(words[first]);
        int gaps = end - first - 1;
        if (gaps == 0) {
            text.append(" ".repeat(spaces));
            return;
        }
        int narrow = spaces / gaps, extra = spaces % gaps;
        for (int gap = 0; gap < gaps; gap++) {
            boolean wide = wideOnLeft ? gap < extra : gap >= gaps - extra;
            text.append(" ".repeat(wide ? narrow + 1 : narrow)).append(words[first + 1 + gap]);
        }
    }
}
