// stage: 3
import java.util.*;

/** Keeps values between calls, and forgets all of them whenever a text changes. */
class Calculator {
    private final Map<String, String> texts = new HashMap<>();
    private final Map<String, Long> values = new HashMap<>();

    void define(String name, String text) {
        texts.put(name, text.replace(" ", ""));
        values.clear();
    }

    Long evaluate(String text) { return new Reader(text.replace(" ", "")).sum(); }

    private Long valueOf(String name) {
        if (!values.containsKey(name)) {
            values.put(name, null);
            if (texts.containsKey(name)) values.put(name, new Reader(texts.get(name)).sum());
        }
        return values.get(name);
    }

    private final class Reader {
        private final String text;
        private int at = 0;

        Reader(String text) { this.text = text; }

        private boolean next(String any) { return at < text.length() && any.indexOf(text.charAt(at)) >= 0; }

        Long sum() {
            Long value = product();
            while (next("+-")) {
                char op = text.charAt(at++);
                Long other = product();
                value = value == null || other == null ? null : (Long) (op == '+' ? value + other : value - other);
            }
            return value;
        }

        private Long product() {
            Long value = atom();
            while (next("*/")) {
                char op = text.charAt(at++);
                Long other = atom();
                if (value == null || other == null || op == '/' && other == 0) value = null;
                else value = op == '*' ? value * other : value / other;
            }
            return value;
        }

        private Long atom() {
            char c = text.charAt(at++);
            if (c == '(') {
                Long value = sum();
                at++;
                return value;
            }
            if (c == '+') return atom();
            if (c == '-') {
                Long value = atom();
                return value == null ? null : (Long) (-value);
            }
            int from = at - 1;
            while (at < text.length() && Character.isLetterOrDigit(text.charAt(at))) at++;
            String word = text.substring(from, at);
            return Character.isDigit(c) ? (Long) Long.parseLong(word) : valueOf(word);
        }
    }
}
