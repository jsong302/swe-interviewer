// stage: 1
import java.util.*;

class TextFromAnExchange {
    private static final String START = "8=X1|";
    private static final int INVALID = -1;
    private static final int TRAILER_LENGTH = "10=000|".length();

    static List<String> decode(String text) {
        List<String> lines = new ArrayList<>();
        int at = text.indexOf(START);
        while (at >= 0) {
            int bodyStart = text.indexOf('|', at + START.length()) + 1;
            int bodyEnd = bodyEnd(text, at, bodyStart);
            int next = at + 1;
            if (bodyEnd != INVALID) {
                lines.add(describe(text.substring(bodyStart, bodyEnd)));
                next = bodyEnd + TRAILER_LENGTH;
            }
            at = text.indexOf(START, next);
        }
        return lines;
    }

    /** Where the body ends if a valid message starts at `at`, or INVALID. */
    private static int bodyEnd(String text, int at, int bodyStart) {
        int lengthAt = at + START.length() + 2;
        if (!text.startsWith("9=", at + START.length()) || bodyStart == 0) return INVALID;
        int length = Integer.parseInt(text.substring(lengthAt, bodyStart - 1));
        if (length == INVALID) return INVALID;

        int end = bodyStart + length;
        if (!text.startsWith("10=", end) || !text.startsWith("|", end + 6)) return INVALID;
        int sum = 0;
        for (int i = at; i < end; i++) sum += text.charAt(i);
        return sum % 256 == number(text, end + 3, end + 6) ? end : INVALID;
    }

    /** The number written in text[from, to), or INVALID if that is not one to four digits. */
    private static int number(String text, int from, int to) {
        if (from >= to || to - from > 4) return INVALID;
        int number = 0;
        for (int i = from; i < to; i++) {
            char c = text.charAt(i);
            if (c < '0' || c > '9') return INVALID;
            number = 10 * number + c - '0';
        }
        return number;
    }

    private static String describe(String body) {
        List<String> words = new ArrayList<>();
        for (String field : body.split("\\|")) {
            int equals = field.indexOf('=');
            String value = field.substring(equals + 1);
            switch (field.substring(0, equals)) {
                case "55" -> words.add(value);
                case "269" -> words.addAll(List.of(value, "-", "-")); // price and size follow in either order
                case "270" -> words.set(words.size() - 2, value);
                case "271" -> words.set(words.size() - 1, value);
                default -> { }
            }
        }
        return String.join(" ", words);
    }
}
